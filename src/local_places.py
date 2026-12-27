"""Location-first venue discovery; opt-in, provider-neutral service boundary.

No user's device location, school address or other personal data is requested.
The operator must configure approved Nominatim/Overpass-compatible endpoints.
"""
from dataclasses import dataclass
import json
import math
import os
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from pathlib import Path

THEME_FILTERS = {
    "food": (("amenity", "marketplace"), ("tourism", "museum")),
    "history": (("tourism", "museum"), ("historic", "castle"), ("historic", "monument")),
    "science": (("tourism", "museum"), ("leisure", "nature_reserve")),
    "environment": (("leisure", "park"), ("leisure", "nature_reserve"), ("leisure", "garden")),
    "arts": (("tourism", "gallery"), ("tourism", "museum"), ("amenity", "arts_centre")),
    "heritage": (("tourism", "museum"), ("historic", "castle"), ("historic", "monument")),
    "sport": (("leisure", "park"), ("leisure", "sports_centre")),
    "technology": (("tourism", "museum"), ("amenity", "library")),
}
MAX_RESPONSE_BYTES = 2_000_000

@dataclass(frozen=True)
class Area:
    label: str
    latitude: float
    longitude: float

@dataclass(frozen=True)
class Venue:
    name: str
    category: str
    source_url: str

    def context(self) -> dict:
        return {"name": self.name, "category": self.category, "source_url": self.source_url}

def _validate_area_text(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 160 or any(ord(c) < 32 for c in value):
        raise ValueError(f"Invalid {label}")
    return value.strip()

def _coordinate(value, low, high):
    coordinate = float(value)
    if not math.isfinite(coordinate) or not low <= coordinate <= high:
        raise ValueError("Invalid coordinates")
    return coordinate

class OSMVenueProvider:
    def __init__(self, geocoder_url: str, overpass_url: str, user_agent: str, *, opener=urlopen):
        for endpoint in (geocoder_url, overpass_url):
            parsed = urlparse(endpoint)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.fragment or parsed.query:
                raise ValueError("Configure an HTTPS provider endpoint")
        self.geocoder_url = geocoder_url
        self.overpass_url = overpass_url
        self.user_agent = _validate_area_text(user_agent, "user agent")
        self.opener = opener

    @classmethod
    def from_env(cls):
        load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=False)
        settings = [os.getenv(key, "") for key in ("EDUPLAN_GEOCODER_URL", "EDUPLAN_OVERPASS_URL", "EDUPLAN_PLACES_USER_AGENT")]
        if not all(settings):
            return None
        return cls(*settings)

    def _json(self, url, data=None):
        headers = {"User-Agent": self.user_agent, "Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        request = Request(url, data=data, headers=headers)
        with self.opener(request, timeout=20) as response:
            payload = response.read(MAX_RESPONSE_BYTES + 1)
        if len(payload) > MAX_RESPONSE_BYTES:
            raise ValueError("Place provider response too large")
        return json.loads(payload)

    def find_areas(self, city: str, country: str) -> list[Area]:
        city = _validate_area_text(city, "city")
        country = _validate_area_text(country, "country")
        query = urlencode({"city": city, "country": country, "format": "jsonv2", "limit": 4})
        results = self._json(f"{self.geocoder_url}?{query}")
        if not isinstance(results, list):
            raise ValueError("Invalid geocoder response")
        areas = []
        for result in results[:4]:
            try:
                label = _validate_area_text(result["display_name"], "area label")
                area = Area(label, _coordinate(result["lat"], -90, 90), _coordinate(result["lon"], -180, 180))
                if area not in areas:
                    areas.append(area)
            except (TypeError, ValueError, KeyError, OverflowError):
                continue
        return areas

    def find_venues(self, area: Area, theme: str, radius_km: int = 10) -> list[Venue]:
        if theme not in THEME_FILTERS or type(radius_km) is not int or not 1 <= radius_km <= 30:
            raise ValueError("Invalid theme or search radius")
        lat = _coordinate(area.latitude, -90, 90)
        lon = _coordinate(area.longitude, -180, 180)
        filters = THEME_FILTERS[theme]
        clauses = "".join(f'nwr(around:{radius_km * 1000},{lat:.6f},{lon:.6f})["{key}"="{value}"]["name"];' for key, value in filters)
        query = f"[out:json][timeout:15];({clauses});out tags 30;"
        results = self._json(self.overpass_url, urlencode({"data": query}).encode())
        if not isinstance(results, dict) or not isinstance(results.get("elements"), list):
            raise ValueError("Invalid venue response")
        venues = []
        seen_names = set()
        for item in results["elements"][:30]:
            try:
                tags = item["tags"]
                name = _validate_area_text(tags["name"], "venue name")
                if not isinstance(tags, dict) or tags.get("access") in ("private", "no"):
                    continue
                category = next((value for key, value in filters if tags.get(key) == value), None)
                kind, identifier = item["type"], item["id"]
                if not category or kind not in ("node", "way", "relation") or type(identifier) is not int or identifier <= 0:
                    continue
                if name.casefold() in seen_names:
                    continue
                seen_names.add(name.casefold())
                venues.append(Venue(name, category, f"https://www.openstreetmap.org/{kind}/{identifier}"))
                if len(venues) == 8:
                    break
            except (TypeError, ValueError, KeyError):
                continue
        return venues
