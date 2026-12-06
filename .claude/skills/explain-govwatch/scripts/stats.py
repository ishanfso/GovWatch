"""Print GovWatch's current figures, read straight from the data files.

Run from the repository root:  python3 .claude/skills/explain-govwatch/scripts/stats.py
"""
import collections
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))


def load(rel, default=None):
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def count(x):
    if isinstance(x, list):
        return len(x)
    if isinstance(x, dict):
        return len(x)
    return 0


issues = load("data/issues.json", []) or []
raw = load("data/raw_tweets.json", []) or []
verdicts = load("data/filter_verdicts.json", {}) or {}

vals = [(v.get("verdict") if isinstance(v, dict) else v) for v in verdicts.values()]
vc = collections.Counter(vals)

print("PIPELINE")
print(f"  posts fetched (raw_tweets.json): {count(raw):,}")
print(f"  posts judged by Claude:          {len(verdicts):,}  (yes {vc.get('yes', 0):,} / no {vc.get('no', 0):,})")
print(f"  complaints on the site:          {len(issues):,}")
if issues:
    dates = sorted(i.get("date", "") for i in issues if i.get("date"))
    if dates:
        print(f"  date range:                      {dates[0][:10]} to {dates[-1][:10]}")
    print("\nBY CATEGORY")
    for k, n in collections.Counter(i.get("category") for i in issues).most_common():
        print(f"  {k:<12} {n:>5}")
    print("\nBY SEVERITY")
    for k, n in collections.Counter(i.get("severity") for i in issues).most_common():
        print(f"  {k:<12} {n:>5}")
    vague = sum(1 for i in issues if i.get("area") in (None, "", "Bangalore", "Bengaluru"))
    warded = sum(1 for i in issues if i.get("ward_no"))
    print("\nLOCATION")
    print(f"  only 'Bangalore', no area:       {vague:,}")
    print(f"  with a ward number:              {warded:,}")
    print("  top areas:", ", ".join(f"{a} {n}" for a, n in collections.Counter(
        i.get("area") for i in issues if i.get("area") not in ("Bangalore", "Bengaluru")).most_common(5)))

print("\nOFFICIALS DIRECTORY (data/officials/)")
for f in ["wards", "issue_routing", "city_corp_contacts", "bbmp_directory", "swm_se", "swm_aee",
          "swm_jhi", "bescom_units", "bwssb_stations", "mlas", "mps", "traffic_rti", "area_ward_lookup"]:
    d = load(f"data/officials/{f}.json")
    if d is not None:
        print(f"  {f + '.json':<26} {count(d):>5} entries")
sys.exit(0)
