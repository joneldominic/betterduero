#!/usr/bin/env python3
"""Pull the public works contracts that name Duero from DPWH's contract list.

    python3 scripts/pull_dpwh_contracts.py

Source: DPWH's list as BetterGov.ph downloaded it, https://budget.bettergov.ph/docs (data files).
Writes public/data/dpwh-contracts.json. Downloads about 15 MB. Standard library only.

Amounts are contract amounts, not payments, and status is as DPWH lists it. Contractor names are
left out on purpose: each contract links to its page on DPWH's own site.
"""
import csv
import datetime as dt
import gzip
import io
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = "https://budget-assets.bettergov.ph/hgab/2027/contractors/downloads/manifest.json"
STATUS = {"Completed", "On-Going", "Not Yet Started", "Terminated", "For Procurement"}


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "community-portal-refresh/1.0"})
    with urllib.request.urlopen(request, timeout=120) as reply:
        return reply.read()


def main():
    manifest = json.loads(get(MANIFEST))
    entry = next(f for f in manifest["files"] if f["key"].startswith("dpwh-contracts"))
    text = gzip.decompress(get(entry["csv"]["url"])).decode("utf-8-sig")
    contracts = []
    for r in csv.DictReader(io.StringIO(text)):
        if not re.search(r"\bduero\b", r["description"], re.I):
            continue
        assert r["status"] in STATUS, r["status"]
        contracts.append({
            "id": r["contract_id"], "url": r["dpwh_url"], "description": " ".join(r["description"].split()),
            "status": r["status"], "progress": float(r["progress_percent"] or 0),
            "amount_php": round(float(r["contract_php"] or 0)) or None, "completed": r["completion_date"][:10] or None,
            "year": int(r["infra_year"])})
    contracts.sort(key=lambda c: (-c["year"], c["id"]))
    out = {"about": {"source": MANIFEST, "notice": manifest["notice"], "list_downloaded": manifest["sources"][0]["downloaded_from"][:10],
                     "retrieved": dt.date.today().isoformat(),
                     "match": 'Descriptions that contain the word "Duero". DPWH cuts them at 255 characters.'},
           "contracts": contracts}
    (ROOT / "public/data/dpwh-contracts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(contracts)} contracts written to public/data/dpwh-contracts.json")


if __name__ == "__main__":
    main()
