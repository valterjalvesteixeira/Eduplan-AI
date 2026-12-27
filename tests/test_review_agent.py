import copy
import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from src.review_agent import REVIEW_CHECKS, ReviewBlocked, require_reviewed, review_plan
from src.planner import generate_reviewed_activity, render_reviewed_activity
from src.project_planner import generate_project, build_project_context
from src.project_exports import project_pdf, render_project
from review_fixtures import pass_verdict
from test_core import example
from test_projects import inputs, fixture

def response(data, finish="stop", refusal=None, raw=False):
    return SimpleNamespace(choices=[SimpleNamespace(finish_reason=finish,message=SimpleNamespace(
        content=data if raw else json.dumps(data),refusal=refusal))])

def review_client(verdict=None):
    client=Mock()
    client.chat.completions.create.return_value=response(pass_verdict() if verdict is None else verdict)
    return client

def single_input():
    return dict(theme="Art",goal="Compare fictional designs",audience="10 years",duration=30,language="en")

class ReviewAgentTests(unittest.TestCase):
    def test_isolated_review_and_complete_context(self):
        generator=Mock()
        generator.chat.completions.create.return_value=response(example())
        reviewer=review_client()
        with patch.dict("os.environ",{"EDUPLAN_REVIEW_MODEL":"separate-review-model"}):
            result=generate_reviewed_activity(client=generator,review_client=reviewer,**single_input())
        self.assertEqual(generator.chat.completions.create.call_count,1)
        self.assertEqual(reviewer.chat.completions.create.call_count,1)
        args=reviewer.chat.completions.create.call_args.kwargs
        self.assertEqual(args["model"],"separate-review-model")
        self.assertEqual(len(args["messages"]),2)
        data=json.loads(args["messages"][1]["content"])
        self.assertEqual(data["context"]["goal"],"Compare fictional designs")
        self.assertEqual(data["draft"],example())
        self.assertEqual(set(result["policy"]["checks"]),set(REVIEW_CHECKS))
        self.assertIn("Objectives",render_reviewed_activity(result,"en"))

    def test_fail_uncertain_missing_unapproved_evidence_and_no_reason(self):
        def changed(path,value):
            v=pass_verdict()
            v["checks"][path]=value
            return v
        malformed=[{"decision":"pass"},pass_verdict()|{"decision":"uncertain"},
                   changed("child_safety",{"status":"fail","observation":"Unsafe request."}),
                   changed("privacy",{"status":"uncertain","observation":"Need more evidence."}),
                   changed("source_grounding",{"status":"pass","observation":""}),
                   changed("age_appropriate",True),
                   pass_verdict()|{"used_evidence_ids":["invented-source"]}]
        for verdict in malformed:
            with self.subTest(verdict=verdict),self.assertRaises(ReviewBlocked):
                review_plan(review_client(verdict),example(),{})

    def test_timeout_truncation_duplicate_keys_and_refusal_block(self):
        for result in (response(pass_verdict(),finish="length"),response(pass_verdict(),refusal="refused"),
                       response('{"decision":"fail","decision":"pass"}',raw=True),
                       response("not json",raw=True)):
            client=Mock()
            client.chat.completions.create.return_value=result
            with self.assertRaises(ReviewBlocked):
                review_plan(client,example(),{})
        client=Mock()
        client.chat.completions.create.side_effect=TimeoutError("secret provider message")
        with self.assertRaisesRegex(ReviewBlocked,"no material released") as error:
            review_plan(client,example(),{})
        self.assertNotIn("secret",str(error.exception))

    def test_no_single_result_on_failed_review(self):
        g=Mock(); g.chat.completions.create.return_value=response(example())
        r=review_client(pass_verdict()|{"decision":"fail"})
        with self.assertRaises(ReviewBlocked):
            generate_reviewed_activity(client=g,review_client=r,**single_input())
        self.assertEqual(g.chat.completions.create.call_count,1)

    def test_project_receipt_rejects_tampered_content_and_context(self):
        c=build_project_context(**inputs())
        g=Mock(); g.chat.completions.create.return_value=response(fixture(c))
        r=review_client(pass_verdict()|{"used_evidence_ids":["london-richmond"]})
        result=generate_project(client=g,review_client=r,**inputs())
        self.assertEqual(result["policy"]["used_evidence_ids"],["london-richmond"])
        self.assertIn("Quercus robur",render_project(result,"en"))
        for mode in ("plan","context","receipt","version"):
            dirty=copy.deepcopy(result)
            if mode=="plan": dirty["plan"]["student_brief"]="Changed after review."
            if mode=="context": dirty["context"]["approved_evidence"][0]["url"]="https://example.invalid"
            if mode=="receipt": del dirty["policy"]
            if mode=="version": dirty["policy"]["review_version"]="old"
            with self.subTest(mode=mode),self.assertRaises(ReviewBlocked):
                project_pdf(dirty,"en",student=True)
        self.assertTrue(project_pdf(result,"en",student=True).startswith(b"%PDF-"))

    def test_project_rejected_before_render(self):
        c=build_project_context(**inputs())
        g=Mock();g.chat.completions.create.return_value=response(fixture(c))
        r=review_client(pass_verdict()|{"decision":"fail"})
        with self.assertRaises(ReviewBlocked):
            generate_project(client=g,review_client=r,**inputs())
        payload=json.loads(r.chat.completions.create.call_args.kwargs["messages"][1]["content"])
        self.assertEqual(payload["context"]["sessions"],4)
        self.assertEqual(payload["context"]["work_mode"],"group")
        self.assertEqual(payload["context"]["presentation_minutes"],30)

if __name__=="__main__":
    unittest.main()
