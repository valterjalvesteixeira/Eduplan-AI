import json
import unittest
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

from src.planner import FIELDS, calculate_cost, generate_structured_plan, render_plan, validate_plan
from src.education_policy import SOCIAL_SHAPE
from review_fixtures import pass_verdict
from src.image_generator import generate_activity_image
from src.pdf_generator import generate_paa_pdf, generate_parents_authorization_pdf, generate_parents_materials_pdf

def example():
    plan = {field: ["Example"] for field in FIELDS}
    plan["summary"] = "Example"
    plan["social_learning"] = SOCIAL_SHAPE.copy()
    plan["steps"] = [{"minutes": 10, "activity": "Introduction"}, {"minutes": 20, "activity": "Practice"}]
    return plan

class CoreTests(unittest.TestCase):
    def test_exact_cost(self):
        self.assertEqual(calculate_cost(3, 0.1), Decimal("0.30"))
        self.assertEqual(calculate_cost(1, 1.005), Decimal("1.01"))

    def test_invalid_costs(self):
        for count, price in [(-1, 2), (1, -2), (1, float("nan")), (1, float("inf"))]:
            with self.subTest(count=count, price=price), self.assertRaises(ValueError):
                calculate_cost(count, price)

    def test_valid_plan(self):
        self.assertEqual(validate_plan(example(), 30), example())

    def test_duration_mismatch(self):
        with self.assertRaises(ValueError):
            validate_plan(example(), 60)

    def test_missing_field(self):
        plan = example()
        del plan["inclusion"]
        with self.assertRaises(ValueError):
            validate_plan(plan, 30)

    def test_invalid_steps(self):
        plan = example()
        plan["steps"][0]["minutes"] = True
        with self.assertRaises(ValueError):
            validate_plan(plan, 21)

    def test_localized_render(self):
        for language, heading in [("pt", "## Objetivos"), ("en", "## Objectives"), ("es", "## Objetivos"), ("fr", "## Objectifs")]:
            self.assertIn(heading, render_plan(example(), language))

    def test_mock_provider_four_languages(self):
        for lang, expected in [("pt", "Portuguese (Portugal)"), ("en", "English"), ("es", "Spanish"), ("fr", "French")]:
            client = Mock()
            client.chat.completions.create.side_effect = [SimpleNamespace(choices=[SimpleNamespace(finish_reason="stop",message=SimpleNamespace(content=json.dumps(payload)))]) for payload in (example(), pass_verdict())]
            plan = generate_structured_plan(client=client, theme="Science", goal="Explore", audience="10 years", duration=30, language=lang)
            self.assertEqual(plan, example())
            args = client.chat.completions.create.call_args_list[0].kwargs
            self.assertEqual(args["response_format"], {"type": "json_object"})
            context = json.loads(args["messages"][1]["content"])
            self.assertEqual(context["language"], expected)
            self.assertNotIn("teacher_name", context)
            self.assertNotIn("emergency_contact", context)
            self.assertNotIn("school_name", context)

    def test_invalid_context_no_api_call(self):
        client = Mock()
        with self.assertRaises(ValueError):
            generate_structured_plan(client=client, theme="Arts", goal="", audience="", duration=30, language="pt")
        client.chat.completions.create.assert_not_called()

    def test_image_bytes(self):
        client = Mock()
        client.images.generate.return_value = SimpleNamespace(data=[SimpleNamespace(b64_json="YWJj")])
        self.assertEqual(generate_activity_image("Science", client=client), b"abc")

    def test_pdf_special_characters(self):
        common = dict(school_name="A & B <School>", theme="Science", audience="10 years", language="en")
        paa = generate_paa_pdf(**common, activity_type="Visit", subject_area="A&B", duration=30, plan_text="<invalid> & text", total_cost=2.0)
        materials = generate_parents_materials_pdf(**common, teacher_name="A & B", student_materials="<book>", meeting_time="", emergency_contact="")
        authorization = generate_parents_authorization_pdf(**common, meeting_time="", transport_mode="Bus", departure_time="", return_time="", price_per_student=2.0, emergency_contact="")
        for pdf in (paa, materials, authorization):
            self.assertTrue(pdf.startswith(b"%PDF-"))

if __name__ == "__main__":
    unittest.main()
