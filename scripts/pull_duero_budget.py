#!/usr/bin/env python3
"""Pull national budget (GAA) lines that name Duero, Bohol and flag the ones to review.

Source: BetterGov.ph Budget API, https://budget.bettergov.ph/api/v1 (no key needed).
Needs Python 3.9+ and nothing else.

  python3 pull_duero_budget.py                       # fetch, check, write JSON
  python3 pull_duero_budget.py --input raw.json      # rebuild from a saved snapshot

Two files are written: the snapshot of what the API returned, and the flagged JSON.
The script stops with an error, and writes no flagged JSON, if its totals do not
match the API's own.

Flags are prompts for a person to check a line. They are never findings about a
project, and no line is dropped: every match stays in the output with its reasons.
"""
import argparse
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://budget.bettergov.ph/api/v1"
QUERY = "duero"
LIMIT = 100          # the API's maximum for /gaa/search, which has no next page
DPWH = "18"          # most lines are here, so its endpoint is the cross-check

DISCLAIMER = {
    "title": "No allegations.",
    "text": (
        "An insertion, deletion, or amount-change candidate describes a provisional "
        "comparison between identified sources. That classification alone does not "
        "establish irregularity or wrongdoing by any office or official and should not "
        "be represented as such. Absence from an API snapshot likewise does not establish "
        "absence from the published NEP or concealment."
    ),
    "url": "https://budget.bettergov.ph/hgab/2027/methodology#disclaimer-no-allegations",
}

# Duero's 21 barangays (PhilAtlas).
BARANGAYS = """Alejawan|Angilan|Anibongan|Bangwalog|Cansuhay|Danao|Duay|Guinsularan|Imelda|Itum|
Langkis|Lobogon|Madua Norte|Madua Sur|Mambool|Mawi|Payao|San Antonio|San Isidro|San Pedro|
Taytay""".replace("\n", "").split("|")

# Bohol's other towns and its city (PhilAtlas).
OTHER_TOWNS = """Alburquerque|Alicia|Anda|Antequera|Baclayon|Balilihan|Batuan|Bien Unido|Bilar|
Buenavista|Calape|Candijay|Carmen|Catigbian|Clarin|Corella|Cortes|Dagohoy|Danao|Dauis|Dimiao|
Garcia Hernandez|Getafe|Guindulman|Inabanga|Jagna|Lila|Loay|Loboc|Loon|Mabini|Maribojoc|Panglao|
Pilar|President Carlos P. Garcia|Sagbayan|San Isidro|San Miguel|Sevilla|Sierra Bullones|Sikatuna|
Tagbilaran|Talibon|Trinidad|Tubigon|Ubay|Valencia""".replace("\n", "").split("|")

# Lines that look like one project but whose wording differs too much to group by name.
KEYWORD_GROUPS = {"legislative building": "legislative building"}


# ---------------------------------------------------------------- fetching

def get_json(base, path, **params):
    url = f"{base}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                               "User-Agent": "budget-pull/1.0"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def fetch(base):
    search = get_json(base, "/gaa/search", q=QUERY, limit=LIMIT)
    matched, amounts = None, {}
    for year in search["meta"]["years"]:
        meta = get_json(base, f"/gaa/departments/{DPWH}/programs",
                        q=QUERY, year=year, limit=1)["meta"]
        matched, amounts[str(year)] = meta["matched"], meta["matched_amount"]
    return {
        "retrieved_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "how": "fetched by pull_duero_budget.py",
        "source": f"{base}/gaa/search?q={QUERY}&limit={LIMIT}",
        "search": search,
        "dpwh_check": {"matched": matched, "matched_amount_by_year": amounts},
    }


# ---------------------------------------------------------------- flagging

def tidy(name):
    return re.sub(r"\s+", " ", name).replace("( ", "(").replace(" )", ")").strip()


def mentions(name, place):
    return re.search(rf"\b{re.escape(place)}\b", name, re.I) is not None


def other_towns_in(name):
    """Other Bohol towns named as a location, not as a Duero barangay or a road name."""
    found = []
    for town in OTHER_TOWNS:
        for m in re.finditer(rf"\b{re.escape(town)}\b", name, re.I):
            after = name[m.end():]
            is_duero_barangay = town in BARANGAYS and re.match(r"\s*,?\s*Duero\b", after, re.I)
            is_road_name = re.match(r"(\s+\w+){0,2}\s+(Road|Rd)\b", after, re.I)
            if not is_duero_barangay and not is_road_name:
                found.append(town)
                break
    return found


def group_key(name):
    """Strip what usually differs between lines for one project: phase, station, punctuation."""
    s = name.lower()
    for text, key in KEYWORD_GROUPS.items():
        if text in s:
            return key
    s = re.sub(r",?\s*sta\..*$", "", s)
    s = re.sub(r"\(?\bphase\s+[ivx\d]+\)?|\(completion\)", "", s)
    s = re.sub(r"\b(in|at|barangay|brgy)\b\.?", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def flags_for(row, name, siblings):
    flags = []

    def add(code, reason):
        flags.append({"code": code, "reason": reason})

    towns = other_towns_in(name)
    duero_address = re.search(r"\bDuero\s*,?\s*Bohol\b", name, re.I)
    if towns and re.search(r"\bDuero\s+and\s+|\band\s+Duero\b", name, re.I):
        add("shared_with_other_town",
            f"The title covers Duero and {', '.join(towns)}. The API gives one amount with no "
            "split, so do not present all of it as Duero's.")
    elif towns:
        add("likely_other_town",
            f"The title places the work in {', '.join(towns)}, Bohol. Duero appears only as part "
            "of a road name, so this is probably not a project in Duero.")
    elif not duero_address:
        add("no_duero_bohol_address",
            'The title names Duero but never says "Duero, Bohol". It is probably the right '
            "Duero; confirm the location before publishing.")

    if not towns and not any(mentions(name, b) for b in BARANGAYS):
        if mentions(name, "Poblacion"):
            add("barangay_unclear",
                'The title says "Poblacion", which is not one of Duero\'s 21 barangay names. '
                "It probably means San Antonio, the listed poblacion.")
        elif duero_address:
            add("no_barangay",
                "The title names no barangay, so the site and any overlap with other lines "
                "cannot be told from it.")

    if siblings:
        add("possible_same_project",
            "Another line has nearly the same title or a different phase of it. Check whether "
            "they are one project before counting them separately.")
    if row["ids_count"] > 1:
        add("several_records_merged",
            f"The API merged {row['ids_count']} budget records under this title. Look at each "
            "record before describing it as a single project.")
    return flags


def suggestion(flags):
    codes = {f["code"] for f in flags}
    if "likely_other_town" in codes:
        return "likely_exclude"
    return "check" if codes else "no_flags"


# ---------------------------------------------------------------- building and checking

def build(raw):
    rows, meta = raw["search"]["data"], raw["search"]["meta"]
    years = [str(y) for y in meta["years"]]
    names = [tidy(r["name"]) for r in rows]
    keys = [group_key(n) for n in names]

    lines = []
    for i, (row, name) in enumerate(zip(rows, names)):
        siblings = [j + 1 for j, k in enumerate(keys) if k == keys[i] and j != i]
        flags = flags_for(row, name, siblings)
        line = {
            "id": i + 1,
            "title": name,
            "department": row["department"],
            "department_id": row["department_id"],
            "agency_id": row["agency_id"],
            # null means no money under this title that year, which is not a finding.
            "amounts_php": {y: row["years"][y]["amount"] or None for y in years},
            "records_merged": row["ids_count"],
            "suggestion": suggestion(flags),
            "flags": flags,
        }
        if siblings:
            line["related_ids"] = siblings
        lines.append(line)

    def totals(pick):
        return {y: sum(l["amounts_php"][y] or 0 for l in lines if pick(l)) for y in years}

    special = {"likely_other_town", "shared_with_other_town"}
    by_code, by_suggestion = {}, {}
    for l in lines:
        by_suggestion[l["suggestion"]] = by_suggestion.get(l["suggestion"], 0) + 1
        for f in l["flags"]:
            by_code[f["code"]] = by_code.get(f["code"], 0) + 1

    return {
        "about": {
            "title": "National budget lines that name Duero, Bohol",
            "scope": f"General Appropriations Act, {years[0]} to {years[-1]}",
            "source": raw["source"],
            "retrieved_at": raw["retrieved_at"],
            "retrieved_how": raw["how"],
            "license": "CC BY 4.0, BetterGov.ph",
            "notes": [
                "Amounts are budgeted pesos as published, not money spent or work finished.",
                "Matches come from project titles. National lines that do not name Duero in "
                "the title are missing, so totals are not everything budgeted for the town.",
                "A flag means a person should check the line. It is not a finding.",
            ],
            "disclaimer": DISCLAIMER,
        },
        "summary": {
            "lines": len(lines),
            "by_suggestion": by_suggestion,
            "by_flag": by_code,
            "total_php_all_matches": totals(lambda l: True),
            "total_php_without_other_town_or_shared": totals(
                lambda l: not special & {f["code"] for f in l["flags"]}),
        },
        "lines": lines,
    }


def check(raw, out):
    """Compare the output with the API's own counts. Returns a list of problems."""
    problems = []
    meta, rows, lines = raw["search"]["meta"], raw["search"]["data"], out["lines"]
    if not len(rows) == meta["returned"] == len(lines):
        problems.append(f"row counts differ: {len(rows)} rows, API says {meta['returned']}, "
                        f"output has {len(lines)}")
    if meta["returned"] >= meta["limit"]:
        problems.append(f"the API returned its limit of {meta['limit']}, so lines may be missing")
    dpwh = [l for l in lines if l["department_id"] == DPWH]
    want = raw["dpwh_check"]
    if len(dpwh) != want["matched"]:
        problems.append(f"DPWH lines: {len(dpwh)} here, {want['matched']} on its own endpoint")
    for year, amount in want["matched_amount_by_year"].items():
        got = sum(l["amounts_php"][year] or 0 for l in dpwh)
        if got != amount:
            problems.append(f"DPWH {year}: {got:,} here, {amount:,} on its own endpoint")
    return problems


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--input", help="rebuild from a saved snapshot instead of fetching")
    p.add_argument("--raw", default="duero_budget_raw.json", help="where to save the snapshot")
    p.add_argument("--out", default="duero_budget_lines.json", help="where to save the result")
    p.add_argument("--base", default=API, help=argparse.SUPPRESS)
    a = p.parse_args()

    if a.input:
        with open(a.input, encoding="utf-8") as f:
            raw = json.load(f)
    else:
        try:
            raw = fetch(a.base)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            sys.exit(f"Could not read the API: {e}")
        write_json(a.raw, raw)

    out = build(raw)
    problems = check(raw, out)
    if problems:
        sys.exit("Checks failed, nothing written:\n- " + "\n- ".join(problems))
    write_json(a.out, out)

    s = out["summary"]
    print(f"{s['lines']} lines, checks passed. {s['by_suggestion']}")
    for l in out["lines"]:
        if l["flags"]:
            print(f"  {l['id']:>2} {l['suggestion']:<14} "
                  f"{', '.join(f['code'] for f in l['flags'])} | {l['title'][:70]}")


if __name__ == "__main__":
    main()
