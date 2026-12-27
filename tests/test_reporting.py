import copy
import unittest
from unittest.mock import Mock
from src.reporting import empty_metrics, record_attempt, operation_rows, project_report, report_rows, csv_bytes, report_pdf
from src.review_agent import ReviewBlocked
from src.project_planner import generate_project, build_project_context
from src.planner import generate_reviewed_activity
from test_core import example
from test_projects import inputs, fixture
from test_review_agent import response, review_client, single_input

class ReportingTests(unittest.TestCase):
    def test_operational_totals_no_event_records(self):
        m=empty_metrics()
        self.assertIsNone(operation_rows(m)[0]["release_rate_pct"])
        for outcome,seconds in (("released",4),("blocked",2),("error",3)):
            m=record_attempt(m,"project",outcome,seconds)
        row=operation_rows(m)[1]
        self.assertEqual(row["attempts"],3)
        self.assertEqual(row["release_rate_pct"],33.3)
        self.assertEqual(row["mean_elapsed_seconds"],3)
        self.assertNotIn("prompt",str(m))
        self.assertIn(b"release_rate_pct",csv_bytes(operation_rows(m)))
        with self.assertRaises(ValueError):
            record_attempt(m,"project","released",float("nan"))

    def reviewed_project(self):
        g=Mock()
        g.chat.completions.create.return_value=response(fixture(build_project_context(**inputs())))
        return generate_project(client=g,review_client=review_client(),**inputs())

    def test_project_planned_and_actual_distinct(self):
        r=self.reviewed_project()
        plan=project_report(r)
        self.assertEqual(plan["planned_minutes"],360)
        self.assertEqual(plan["planned_sessions"],4)
        self.assertIsNone(plan["actual"])
        self.assertEqual(plan["automated_checks_passed"],13)
        actual={"sessions_completed":3,"minutes_delivered":270,"objectives_addressed":1,"work_units_submitted":2}
        report=project_report(r,actual)
        self.assertEqual(report["actual"]["session_completion_pct"],75)
        self.assertEqual(report["actual"]["minutes_variance"],-90)
        self.assertNotIn("London",str(report))
        for lang in ("pt","en","es","fr"):
            self.assertTrue(report_pdf(report,lang).startswith(b"%PDF-"))
            self.assertTrue(csv_bytes(report_rows(report,lang)).startswith(b"\xef\xbb\xbf"))
        self.assertIsNone(project_report(r)["actual"])

    def test_impossible_actuals_rejected(self):
        r=self.reviewed_project()
        actual={"sessions_completed":3,"minutes_delivered":270,"objectives_addressed":1,"work_units_submitted":2}
        for change in ({"sessions_completed":5},{"objectives_addressed":10},{"work_units_submitted":999},{"minutes_delivered":0},{"student_name":"x"}):
            with self.assertRaises(ValueError):
                project_report(r,actual|change)

    def test_report_requires_review(self):
        r=self.reviewed_project();r["plan"]["title"]="changed"
        with self.assertRaises(ReviewBlocked):project_report(r)

    def test_single_activity(self):
        g=Mock();g.chat.completions.create.return_value=response(example())
        result=generate_reviewed_activity(client=g,review_client=review_client(),**single_input())
        r=project_report(result,{"sessions_completed":1,"minutes_delivered":40,"objectives_addressed":1})
        self.assertEqual(r["actual"]["minutes_variance"],10)
        self.assertIsNone(r["planned_work_units"])

if __name__=="__main__":
    unittest.main()
