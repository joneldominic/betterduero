#!/usr/bin/env python3
"""Download public places in Duero from OpenStreetMap into public/data/osm-places.json.

    python3 scripts/pull_osm_places.py          writes public/data/osm-places.json
    python3 scripts/pull_osm_places.py OUT.json writes somewhere else, to compare first

It asks the Overpass API for schools, halls, offices, health posts, churches and landmarks in a
box around Duero, keeps those inside the town outline from public/data/barangay-boundaries.geojson, and
names the barangay each one is in. Shops and eateries are left out. OpenStreetMap is edited by
volunteers, so a place can be missing, misplaced or misnamed: the map page says so.
The data is (c) OpenStreetMap contributors, under the Open Database License (ODbL).
Only the Python standard library is used. It needs an internet connection.
"""
import datetime as dt
import json
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
API = "https://overpass-api.de/api/interpreter"

# (test on the tags, kind, category). The first match wins, so the narrow tests come first.
def named(t, *words):
    name = t.get("name", "").lower()
    return any(w in name for w in words)


BARANGAY_WORDS = ("barangay", "brgy", "multi", "hall", "purok", "pambarangay", "kabataan", "sk office", "tanod", "stage")
RULES = [
    (lambda t: named(t, "day care", "daycare"), "daycare", "school"),
    (lambda t: t.get("amenity") == "townhall" and named(t, "municipal"), "townhall", "gov"),
    # The other halls mapped in Duero are barangay halls and multi-purpose halls
    (lambda t: t.get("amenity") == "townhall", "brgy-hall", "barangay"),
    (lambda t: t.get("office") == "government" and named(t, *BARANGAY_WORDS), "brgy-hall", "barangay"),
    (lambda t: t.get("office") == "government", "gov-office", "gov"),
    (lambda t: t.get("amenity") == "police", "police", "gov"),
    (lambda t: t.get("amenity") == "fire_station", "fire", "gov"),
    (lambda t: t.get("amenity") == "prison", "jail", "gov"),
    (lambda t: t.get("amenity") in ("courthouse", "post_office"), "gov-office", "gov"),
    (lambda t: t.get("amenity") == "community_centre", "community", "barangay"),
    (lambda t: t.get("amenity") == "social_facility", "social", "barangay"),
    (lambda t: t.get("amenity") == "hospital", "hospital", "health"),
    (lambda t: t.get("amenity") in ("clinic", "doctors"), "clinic", "health"),
    (lambda t: t.get("amenity") == "health_post", "health-post", "health"),
    (lambda t: t.get("amenity") == "dentist", "dentist", "health"),
    (lambda t: t.get("amenity") == "pharmacy", "pharmacy", "health"),
    (lambda t: "healthcare" in t, "health", "health"),
    (lambda t: t.get("amenity") in ("college", "university"), "college", "school"),
    (lambda t: t.get("amenity") == "school", "school", "school"),
    (lambda t: t.get("amenity") == "kindergarten", "kinder", "school"),
    (lambda t: t.get("amenity") == "childcare", "daycare", "school"),
    (lambda t: t.get("amenity") == "library", "library", "school"),
    (lambda t: t.get("amenity") in ("place_of_worship", "monastery"), "church", "church"),
    (lambda t: t.get("tourism") == "viewpoint", "viewpoint", "landmark"),
    (lambda t: t.get("tourism") in ("attraction", "camp_site", "gallery", "museum"), "attraction", "landmark"),
    (lambda t: "historic" in t, "historic", "landmark"),
    (lambda t: t.get("natural") == "peak", "peak", "landmark"),
    (lambda t: t.get("leisure") in ("park", "sports_centre", "stadium"), "park", "landmark"),
    (lambda t: t.get("amenity") == "marketplace", "market", "landmark"),
    (lambda t: t.get("amenity") in ("bus_station", "ferry_terminal"), "terminal", "landmark"),
]
CATEGORIES = ["gov", "barangay", "health", "school", "church", "landmark"]


def inside(lng, lat, ring):
    """Ray casting: is the point inside the ring of [lng, lat] pairs?"""
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > lat) != (y2 > lat) and lng < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def rings(geometry):
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    return [p[0] for p in polygons]


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "public/data/osm-places.json"
    shapes = json.loads((ROOT / "public/data/barangay-boundaries.geojson").read_text(encoding="utf-8"))
    outline = shapes["outline"]
    s, w = min(p[1] for p in outline), min(p[0] for p in outline)
    n, e = max(p[1] for p in outline), max(p[0] for p in outline)
    box = f"{s:.4f},{w:.4f},{n:.4f},{e:.4f}"
    query = f"""[out:json][timeout:90];
(
  nwr["amenity"]({box});
  nwr["office"="government"]({box});
  nwr["tourism"]({box});
  nwr["healthcare"]({box});
  nwr["historic"]({box});
  nwr["natural"="peak"]({box});
  nwr["leisure"~"^(park|sports_centre|stadium)$"]({box});
);
out center tags;"""
    request = Request(API, data=urlencode({"data": query}).encode(), headers={"User-Agent": "betterduero-data/1.0"})
    with urlopen(request, timeout=120) as response:
        raw = json.load(response)

    places = []
    for el in raw["elements"]:
        tags = el.get("tags", {})
        lat, lng = (el["lat"], el["lon"]) if el["type"] == "node" else (el["center"]["lat"], el["center"]["lon"])
        if not inside(lng, lat, outline):
            continue
        rule = next(((kind, cat) for test, kind, cat in RULES if test(tags)), None)
        if not rule:
            continue
        barangay = next((f["properties"]["name"] for f in shapes["features"]
                         if any(inside(lng, lat, r) for r in rings(f["geometry"]))), None)
        places.append({
            "osm": f'{el["type"]}/{el["id"]}',
            "name": tags.get("name") or None,
            "kind": rule[0],
            "category": rule[1],
            "lat": round(lat, 6),
            "lng": round(lng, 6),
            "barangay": barangay,
        })
    places.sort(key=lambda p: (CATEGORIES.index(p["category"]), p["name"] is None, (p["name"] or "").lower(), p["osm"]))
    data = {
        "about": {
            "source": {"label": "OpenStreetMap contributors", "url": "https://www.openstreetmap.org/copyright",
                       "checked": dt.date.today().isoformat()},
            "license": "Open Database License (ODbL) 1.0",
            "osm_data_as_of": raw.get("osm3s", {}).get("timestamp_osm_base"),
            "made_by": "scripts/pull_osm_places.py",
        },
        "places": places,
    }
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    counts = {c: sum(p["category"] == c for p in places) for c in CATEGORIES}
    print(f"Wrote {len(places)} places to {out}: {counts}, {sum(p['name'] is None for p in places)} without a name")


if __name__ == "__main__":
    main()
