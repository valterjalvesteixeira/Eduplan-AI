"""Small, explicitly covered starter catalog, with venue-owned source URLs."""
from src.local_places import Venue

CHECKED_ON = "2026-12-27"
# Venue name, type, venue-owned page, relevant theme keys.
CATALOG = {
    ("london", "united kingdom"): [
        (Venue("Natural History Museum", "museum", "https://www.nhm.ac.uk/schools/school-visits-at-south-kensington.html"), ("science", "environment", "history")),
    ],
    ("new york", "united states"): [
        (Venue("American Museum of Natural History", "museum", "https://www.amnh.org/plan-your-visit/field-trips"), ("science", "environment", "history")),
        (Venue("The Metropolitan Museum of Art", "museum", "https://www.metmuseum.org/plan-your-visit/group-visits/k-12-school-groups"), ("arts", "history", "heritage")),
    ],
    ("sydney", "australia"): [
        (Venue("Australian Museum", "museum", "https://australian.museum/learn/teachers/"), ("science", "environment", "history", "heritage")),
        (Venue("Museum of Sydney", "museum", "https://mhnsw.au/learning/whose-place/"), ("history", "heritage")),
    ],
    ("singapore", "singapore"): [
        (Venue("National Gallery Singapore", "gallery", "https://www.nationalgallery.sg/sg/en/visit/school-group-visits.html"), ("arts", "history", "heritage")),
    ],
}
COUNTRY_ALIASES = {"uk": "united kingdom", "united kingdom": "united kingdom", "england": "united kingdom",
                   "reino unido": "united kingdom", "royaume-uni": "united kingdom",
                   "us": "united states", "usa": "united states", "united states of america": "united states",
                   "estados unidos": "united states", "états-unis": "united states",
                   "austrália": "australia", "australie": "australia", "singapura": "singapore", "singapour": "singapore", "singapur": "singapore"}
CITY_ALIASES = {"londres": "london", "new york city": "new york", "nyc": "new york",
                "nova iorque": "new york", "nueva york": "new york", "singapura": "singapore",
                "singapour": "singapore", "singapur": "singapore"}

def places_for(city: str, country: str, theme: str | None = None) -> list[Venue]:
    city = city.strip().casefold()
    country = country.strip().casefold()
    key = CITY_ALIASES.get(city, city), COUNTRY_ALIASES.get(country, country)
    return [venue for venue, themes in CATALOG.get(key, []) if theme is None or theme in themes]

def is_catalog_venue(city: str, country: str, venue: dict) -> bool:
    return any(item.context() == venue for item in places_for(city, country))
