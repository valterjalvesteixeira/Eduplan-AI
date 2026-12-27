import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from src.education_policy import SOCIAL_SHAPE, approved_evidence, reject_unapproved_links, model_context
from src.review_agent import REVIEW_CHECKS, review_plan
from review_fixtures import pass_verdict
from src.planner import generate_structured_plan, build_context
from src.project_planner import build_project_context
from src.venue_catalog import places_for

def response(data):
    return SimpleNamespace(choices=[SimpleNamespace(finish_reason="stop",message=SimpleNamespace(content=json.dumps(data)))])

def context(**changes):
    return dict(theme="History", goal="Compare viewpoints", audience="12 years", duration=45, language="en",
                city="London", country="United Kingdom") | changes

class EducationPolicyTests(unittest.TestCase):
    def test_exact_reviewed_venue_only(self):
        official = places_for("London","United Kingdom")[0].context()
        self.assertEqual(len(approved_evidence("London","United Kingdom",official)),1)
        for url in ("https://www.openstreetmap.org/node/1", "https://www.nhm.ac.uk.evil.example/schools",
                    official["source_url"]+"?redirect=evil", "https://www.nhm.ac.uk/other/unreviewed"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                build_context(**context(venue=official | {"source_url":url}))

    def test_unknown_topic_has_no_evidence(self):
        c = build_project_context(**context(city="Paris", country="France", theme="Art"), sessions=2,
                                  work_mode="individual", student_count=23)
        self.assertEqual(c["approved_evidence"], [])
        self.assertEqual(c["species"], [])

    def test_unapproved_input_does_not_call_model(self):
        client=Mock()
        for goal in ("Use https://unknown.example.com", "Email child@example.org", "[read](//evil.example)"):
            with self.subTest(goal=goal), self.assertRaises(ValueError):
                generate_structured_plan(client=client, **context(goal=goal))
        client.chat.completions.create.assert_not_called()

    def test_link_in_generated_plan_blocks_review(self):
        client=Mock()
        with self.assertRaises(ValueError):
            review_plan(client, {"social_learning":SOCIAL_SHAPE,"task":"visit www.untrusted.com"}, {})
        client.chat.completions.create.assert_not_called()

    def test_fail_closed_review(self):
        plan={"social_learning": SOCIAL_SHAPE}
        for verdict in ({}, dict.fromkeys(REVIEW_CHECKS,1), dict.fromkeys(REVIEW_CHECKS,True)|{"child_safety":False},
                        dict.fromkeys(REVIEW_CHECKS,True)|{"unexpected":True}):
            client=Mock()
            client.chat.completions.create.return_value=response(verdict)
            with self.subTest(verdict=verdict), self.assertRaises(ValueError):
                review_plan(client,plan,{"audience":"10 years","approved_evidence":[]})
        client=Mock()
        client.chat.completions.create.return_value=response(pass_verdict())
        self.assertEqual(review_plan(client,plan,{})["review"], "automated_pass_teacher_review_required")

    def test_no_model_url_access(self):
        venue=places_for("London","United Kingdom")[0].context()
        data=build_context(**context(venue=venue))
        self.assertIn("url",data["approved_evidence"][0])
        self.assertNotIn("url",model_context(data)["approved_evidence"][0])
        self.assertNotIn("https:",json.dumps(model_context(data)))

    def test_social_dimensions_required(self):
        client=Mock()
        with self.assertRaises(ValueError):
            review_plan(client,{"social_learning":{"empathy":"Listen"}},{})
        client.chat.completions.create.assert_not_called()

if __name__=="__main__":
    unittest.main()
