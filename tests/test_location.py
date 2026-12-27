import io
import json
import unittest
from unittest.mock import Mock, patch
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse

from src.local_places import Area, OSMVenueProvider
from src.venue_catalog import places_for
from src.education_policy import SOCIAL_SHAPE
from review_fixtures import pass_verdict
from src.planner import FIELDS, build_context, generate_structured_plan

def provider_response(data):
    return io.BytesIO(json.dumps(data).encode())

def provider(*responses):
    mock = Mock(side_effect=[provider_response(r) for r in responses])
    instance = OSMVenueProvider("https://geocoder.example.invalid/search", "https://overpass.example.invalid/interpreter", "EduPlan test (test@example.invalid)", opener=mock)
    return instance, mock

def context(**changes):
    values = dict(theme="History", goal="", audience="10 years", duration=30, language="en",
                  city="Porto", country="Portugal", education_stage="Primary")
    return build_context(**(values | changes))

class LocationTests(unittest.TestCase):
    def test_catalog_exact_city_country_theme(self):
        venues = places_for("Sydney", "Australia", "science")
        self.assertEqual([v.name for v in venues], ["Australian Museum"])
        self.assertFalse(places_for("Sydney", "Canada", "science"))
        self.assertFalse(places_for("Unknown", "Australia", "science"))
        payload = context(city="Sydney", country="Australia", venue=venues[0].context())
        self.assertEqual(payload["selected_venue"]["name"], "Australian Museum")
        with self.assertRaises(ValueError):
            context(venue=venues[0].context())

    def test_goal_optional_location_and_stage(self):
        result = context()
        self.assertIn("Suggest", result["goal"])
        self.assertEqual(result["city"], "Porto")
        self.assertEqual(result["education_stage"], "Primary")
        self.assertNotIn("selected_venue", result)

    def test_partial_location_rejected(self):
        with self.assertRaises(ValueError):
            context(country="")

    def test_unverified_source_rejected(self):
        with self.assertRaises(ValueError):
            context(venue={"name": "Museum", "category": "museum", "source_url": "https://unverified.example.invalid"})

    def test_venue_requires_location(self):
        with self.assertRaises(ValueError):
            context(city="", country="", venue={"name": "Museum", "category": "museum", "source_url": "https://www.openstreetmap.org/node/1"})

    def test_only_selected_venue_data_in_prompt(self):
        client = Mock()
        plan = {field: ["Example"] for field in FIELDS}
        plan["summary"] = "Example"
        plan["social_learning"] = SOCIAL_SHAPE.copy()
        plan["steps"] = [{"minutes": 30, "activity": "Explore"}]
        client.chat.completions.create.side_effect = [SimpleNamespace(choices=[SimpleNamespace(finish_reason="stop",message=SimpleNamespace(content=json.dumps(payload)))]) for payload in (plan, pass_verdict())]
        generate_structured_plan(client=client, theme="History", goal="", audience="10 years", duration=30, language="en",
            city="Sydney", country="Australia", education_stage="Primary",
            venue=places_for("Sydney","Australia","science")[0].context())
        messages = client.chat.completions.create.call_args_list[0].kwargs["messages"]
        data = json.loads(messages[1]["content"])
        self.assertEqual(data["selected_venue"], {"name": "Australian Museum", "category": "museum"})
        self.assertNotIn("source_url", data["selected_venue"])
        self.assertIn("never invent named places", messages[0]["content"])

    def test_geocode_candidates_no_device_location(self):
        p, request = provider([{"display_name": "Porto, Portugal", "lat": "41.15", "lon": "-8.61"},
                               {"display_name":"Invalid", "lat":"NaN","lon":"-8"}])
        self.assertEqual(p.find_areas("Porto", "Portugal"), [Area("Porto, Portugal", 41.15, -8.61)])
        params = parse_qs(urlparse(request.call_args.args[0].full_url).query)
        self.assertEqual(params["city"], ["Porto"])
        self.assertEqual(params["country"], ["Portugal"])
        self.assertNotIn("lat", params)

    def test_venues_filtered_and_sourced(self):
        p, request = provider({"elements":[
            {"type":"node","id":123,"tags":{"tourism":"museum","name":"Example Museum"}},
            {"type":"way","id":124,"tags":{"tourism":"museum","name":"Example Museum"}},
            {"type":"node","id":125,"tags":{"tourism":"museum","name":"Private collection","access":"private"}},
            {"type":"node","id":126,"tags":{"amenity":"restaurant","name":"Restaurant"}},
            {"type":"node","id":127,"tags":{"tourism":"museum"}},
        ]})
        venues = p.find_venues(Area("Example City", 41.15, -8.61), "history", 5)
        self.assertEqual(len(venues), 1)
        self.assertEqual(venues[0].source_url, "https://www.openstreetmap.org/node/123")
        query = parse_qs(request.call_args.args[0].data.decode())["data"][0]
        self.assertIn("around:5000", query)
        self.assertIn('["tourism"="museum"]', query)

    def test_invalid_theme_no_request(self):
        p, request = provider()
        with self.assertRaises(ValueError):
            p.find_venues(Area("Example", 1, 2), "malicious")
        request.assert_not_called()

    def test_default_no_external_provider(self):
        with patch("src.local_places.load_dotenv"), patch.dict("os.environ", {}, clear=True):
            self.assertIsNone(OSMVenueProvider.from_env())

    def test_reject_insecure_endpoints(self):
        with self.assertRaises(ValueError):
            OSMVenueProvider("http://insecure.example.invalid", "https://example.invalid", "EduPlan test")

if __name__ == "__main__":
    unittest.main()
