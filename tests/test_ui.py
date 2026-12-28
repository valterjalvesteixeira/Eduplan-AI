"""Streamlit smoke tests; run in CI after dependency installation."""
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Streamlit not installed")
class UIFlowTests(unittest.TestCase):
    def test_location_first_defaults_and_visit_fallback(self):
        from streamlit.testing.v1 import AppTest
        app_path = str(Path(__file__).resolve().parents[1] / "app.py")
        with patch("src.local_places.OSMVenueProvider.from_env", return_value=None):
            app = AppTest.from_file(app_path).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.text_input(key="planning_city").label, "City / locality")
            self.assertEqual(app.text_input(key="planning_country").label, "Country")
            app.text_input(key="planning_city").set_value("Sydney")
            app.text_input(key="planning_country").set_value("Australia")
            setting = next(widget for widget in app.radio if widget.label == "Learning setting")
            setting.set_value("Study visit")
            app.run()
            self.assertFalse(app.exception)
            self.assertFalse(any("Local search is not configured" in item.value for item in app.info))
            self.assertTrue(any("Australian Museum" in str(widget.options) for widget in app.selectbox))

    def test_project_controls(self):
        from streamlit.testing.v1 import AppTest
        app_path = str(Path(__file__).resolve().parents[1] / "app.py")
        app = AppTest.from_file(app_path).run()
        app.radio(key="planning_mode").set_value("project")
        app.run()
        self.assertFalse(app.exception)
        self.assertTrue(any(x.value == "360 min" for x in app.metric))
        app.checkbox(key="project_species").check()
        app.run()
        self.assertFalse(app.exception)
        self.assertTrue(any(x.label == "Number of distinct species" and x.value == 10 for x in app.number_input))

    def test_reporting_mode_empty_session(self):
        from streamlit.testing.v1 import AppTest
        app_path = str(Path(__file__).resolve().parents[1] / "app.py")
        app = AppTest.from_file(app_path).run()
        app.radio(key="planning_mode").set_value("reports")
        app.run()
        self.assertFalse(app.exception)
        self.assertTrue(any(x.value == "Operational analytics — this browser session" for x in app.subheader))
        self.assertEqual(len([x for x in app.metric if x.label == "Attempts"]),2)

    def test_offline_only_launch(self):
        from streamlit.testing.v1 import AppTest
        app_path = str(Path(__file__).resolve().parents[1] / "app.py")
        with patch.dict("os.environ",{"EDUPLAN_OFFLINE_ONLY":"1"}):
            app = AppTest.from_file(app_path).run()
            self.assertFalse(app.exception)
            self.assertTrue(any("DEMONSTRATION ONLY" in x.value for x in app.warning))
            self.assertTrue(any(x.value=="Offline demo (no API)" for x in app.subheader))
            self.assertEqual(len(app.radio(key="planning_mode").options),2)

if __name__ == "__main__":
    unittest.main()
