import unittest
from unittest.mock import Mock,patch
from src.offline_demo import demo_project,sample_pdf,simulated_delivery
from src.review_agent import require_reviewed,ReviewBlocked
from src.planner import generate_reviewed_activity
from src.project_planner import generate_project

class OfflineDemoTests(unittest.TestCase):
    def test_examples_are_not_reviewed_and_no_model_call(self):
        for topic in ("nature","city"):
            for lang in ("pt","en"):
                for mode in ("group","individual"):
                    d=demo_project(topic,lang,mode)
                    self.assertTrue(d["demo_only"])
                    self.assertFalse(d["ai_reviewed"])
                    self.assertEqual(d["context"]["total_minutes"],360)
                    self.assertNotIn("policy",d)
                    self.assertEqual(len(d["context"]["species"]),10 if topic=="nature" else 0)
                    self.assertTrue(sample_pdf(d).startswith(b"%PDF-"))
                    with self.assertRaises(ReviewBlocked):require_reviewed(d)
    def test_demo_pdf_uses_fixed_data(self):
        demo=demo_project()
        demo["title"]="Unreviewed user text"
        with patch("src.offline_demo._build_pdf",return_value=b"demo") as pdf:
            sample_pdf(demo)
            self.assertNotIn("Unreviewed user text",str(pdf.call_args))
            self.assertEqual(pdf.call_args.kwargs["watermark"],"DEMO — NOT AI REVIEWED")
    def test_demo_metrics_are_separate(self):
        self.assertEqual(simulated_delivery(demo_project(),3),{"demo_only":True,"sessions_completed":3,"minutes_delivered":270,"completion_pct":75})
        with self.assertRaises(ValueError):simulated_delivery(demo_project(),5)
    def test_offline_flag_blocks_live_generation(self):
        client=Mock()
        with patch.dict("os.environ",{"EDUPLAN_OFFLINE_ONLY":"1"}):
            for fn in (generate_reviewed_activity,generate_project):
                with self.assertRaisesRegex(ValueError,"Offline-only"):
                    fn(client=client)
        client.chat.completions.create.assert_not_called()
