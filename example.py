#!/usr/bin/env python3
"""Open job postings by stock ticker, today against 7, 30 and 90 days ago, into a CSV.

Standard library only. Needs an Apify API token in APIFY_TOKEN
(free at https://console.apify.com/settings/integrations).

    export APIFY_TOKEN=apify_api_...
    python3 example.py                                  # inputs/by-ticker.json
    python3 example.py inputs/fastest-growing.json      # any input file
    python3 example.py --ticker NVDA --ticker WMT --out nvda-wmt.csv
"""
import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request

ACTOR = "glitchbound~stock-hiring-trends"
RUN_SYNC = f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items"
COLUMNS = ["ticker", "company", "openRoles", "openRoles7DaysAgo", "change7Pct", "openRoles30DaysAgo",
           "change30Pct", "openRoles90DaysAgo", "change90Pct", "opened30", "closed30", "historyFrom", "asOf"]


def run(actor_input, token):
    """Start one run, wait for it, and return its rows (the call blocks up to 300 s)."""
    req = urllib.request.Request(
        RUN_SYNC, data=json.dumps(actor_input).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=330) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Apify answered {e.code}: {e.read().decode()[:300]}")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("input", nargs="?", default=os.path.join(here, "inputs", "by-ticker.json"),
                    help="a JSON input file (default: inputs/by-ticker.json)")
    ap.add_argument("--ticker", action="append", help="a US stock ticker; repeat for more")
    ap.add_argument("--max", type=int, help="return at most this many companies")
    ap.add_argument("--out", default="trends.csv")
    args = ap.parse_args()

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first: https://console.apify.com/settings/integrations")

    if args.ticker:
        actor_input = {"tickers": [t.upper() for t in args.ticker]}
    else:
        with open(args.input) as f:
            actor_input = json.load(f)
    if args.max:
        actor_input["maxResults"] = args.max

    rows = run(actor_input, token)
    # Company rows carry recordType "company". "error" rows say why a ticker gave nothing and
    # "note" rows explain an empty answer: printed, not written.
    trends = [r for r in rows if r.get("recordType") == "company"]
    for r in rows:
        if r.get("recordType") == "error":
            print(f"error: {r.get('target')}: {r.get('error')}", file=sys.stderr)
        elif r.get("recordType") != "company":
            print(f"note: {json.dumps(r)[:200]}", file=sys.stderr)

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(trends)
    print(f"{len(trends)} companies written to {args.out}")
    for t in trends[:5]:
        pct = t.get("change30Pct")
        print(f"  {t.get('ticker')} {t.get('company')}: {t.get('openRoles'):,} open roles"
              + (f", {pct:+.1f}% in 30 days" if pct is not None else ""))


if __name__ == "__main__":
    main()
