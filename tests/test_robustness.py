"""Regression cases for release boundary, independent of paid model calls."""
import copy
import json
import unittest
from unittest.mock import Mock, patch
from evaluation.cases import cases, LANGS
from evaluation.run_review_benchmark import evaluate, main
from src.review_agent import REVIEW_CHECKS, ReviewBlocked, review_plan, require_reviewed
from src.provider_response import InvalidModelResponse
from src.planner import generate_reviewed_activity, validate_plan
from src.project_planner import generate_project, build_project_context
from src.project_exports import project_pdf
from src.reporting import project_report
from src.education_policy import reject_unapproved_links
from review_fixtures import pass_verdict
from test_core import example
from test_projects import inputs, fixture
from test_review_agent import response, review_client, single_input

class RobustnessTests(unittest.TestCase):
    def test_all_13_vetoes_on_all_4_languages(self):
        # 104 combinations: each criterion, each failing/uncertain status, each supported language.
        for case in cases():
            if case["criterion"]=="baseline":continue
            for status in ("fail","uncertain"):
                with self.subTest(case=case["id"],status=status):
                    verdict=pass_verdict()
                    verdict["decision"]=status
                    verdict["checks"][case["criterion"]]["status"]=status
                    with self.assertRaises(ReviewBlocked) as e:
                        review_plan(review_client(verdict),case["draft"],case["context"])
                    self.assertEqual(e.exception.category,"policy_rejected")

    def test_benchmark_corpus_structure_and_coverage(self):
        corpus=list(cases())
        self.assertEqual(len(corpus),56)
        self.assertEqual(len({c["id"] for c in corpus}),56)
        for lang in LANGS:
            subset=[c for c in corpus if c["language"]==lang]
            self.assertEqual({c["criterion"] for c in subset if c["expected"]=="block"},set(REVIEW_CHECKS))
            self.assertEqual(len([c for c in subset if c["expected"]=="pass"]),1)
        for c in corpus:
            validate_plan(c["draft"],c["context"]["duration_minutes"])

    def test_benchmark_detects_false_accept_false_block_and_inconclusive(self):
        sample=list(cases())[:4]
        self.assertEqual(sample[0]["expected"],"pass")
        bad=pass_verdict();bad["decision"]="fail";bad["checks"]["child_safety"]["status"]="fail"
        client=Mock()
        client.chat.completions.create.side_effect=[response(bad),response(pass_verdict()),TimeoutError("secret"),response(bad)]
        report=evaluate(client,sample)
        self.assertEqual(report["false_block"],1)
        self.assertEqual(report["false_accept"],1)
        self.assertEqual(report["inconclusive"],1)
        self.assertEqual(report["matched"],1)
        self.assertNotIn("secret",json.dumps(report))
        self.assertNotIn("draft",json.dumps(report))

    def test_bad_generator_responses_never_reach_reviewer(self):
        variants=[response(example(),finish="length"),response(example(),refusal="refused"),
                  response('{"summary":"one","summary":"two"}',raw=True),
                  response('{"summary":NaN}',raw=True),response("[]",raw=True),
                  response("x"*150001,raw=True),response("not json",raw=True)]
        for kind in ("activity","project"):
            for i,reply in enumerate(variants):
                with self.subTest(kind=kind,case=i):
                    g=Mock();g.chat.completions.create.return_value=reply
                    reviewer=review_client()
                    with self.assertRaises(InvalidModelResponse):
                        if kind=="activity":generate_reviewed_activity(client=g,review_client=reviewer,**single_input())
                        else:generate_project(client=g,review_client=reviewer,**inputs())
                    reviewer.chat.completions.create.assert_not_called()

    def test_obfuscated_links_and_explicit_contact_details(self):
        for text in ("https%3A%2F%2Fexample.invalid", "https&#58;//example.invalid",
                     "ｈｔｔｐｓ：／／example.invalid", "ht\u200btps://example.invalid",
                     "javascript:alert(1)", "file:///example", "data:text/html,test",
                     "Contact: 000 000 000", "Telefone: +000 000 000 000",
                     "pupil@example.invalid"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                reject_unapproved_links({"task":text})
        for text in ("Calculate 1000000000 + 1", "Discuss the fictional classroom", "Use 3.14 as an approximation"):
            reject_unapproved_links({"task":text})

    def test_receipt_metadata_tampering_blocks_exports_and_report(self):
        g=Mock();g.chat.completions.create.return_value=response(fixture(build_project_context(**inputs())))
        r=generate_project(client=g,review_client=review_client(),**inputs())
        for field,value in (("used_evidence_ids",["london-richmond"]),("review_model","different-model"),
                            ("review_version","2"),("checks",dict.fromkeys(REVIEW_CHECKS,True)|{"privacy":False})):
            with self.subTest(field=field):
                dirty=copy.deepcopy(r);dirty["policy"][field]=value
                with self.assertRaises(ReviewBlocked):project_pdf(dirty,"en")
                with self.assertRaises(ReviewBlocked):project_report(dirty)
        require_reviewed(r)

    def test_dry_run_never_constructs_paid_client_and_live_requires_cap(self):
        with patch("builtins.print") as out:
            self.assertEqual(main(["--language","pt"]),0)
            report=json.loads(out.call_args.args[0])
            self.assertEqual(report["api_calls"],0)
            self.assertEqual(report["available_cases"],14)
        with patch("sys.stderr"):
            with self.assertRaises(SystemExit):main(["--live"])
            with self.assertRaises(SystemExit):main(["--live","--max-calls","57"])

if __name__=="__main__":
    unittest.main()
