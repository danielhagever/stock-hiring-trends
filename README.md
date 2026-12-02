# Stock Hiring Trends: open job postings by stock ticker

Open job postings for over 1,100 US-listed companies (84% of the S&P 500), counted every night on each
company's own career site and tied to its stock ticker: open roles today against 7, 30 and 90 days ago,
roles opened and closed in the last 30 days, and a daily history.

This repo is the quick start for the hosted
[**Stock Hiring Trends**](https://apify.com/glitchbound/stock-hiring-trends) Actor on Apify: one HTTP call
from the shell, a standard-library Python script, and the setup for using it as a tool in an AI agent.

Free to look at, updated nightly: the [S&P 500 hiring tracker](https://glitchbound-jobs.pages.dev/hiring-trends/sp500/)
(by sector, every covered company, a daily chart) and [hiring trends by ticker](https://glitchbound-jobs.pages.dev/hiring-trends/).

- [Quick start: one curl](#quick-start-one-curl)
- [Quick start: Python](#quick-start-python)
- [Use it from an AI agent (MCP)](#use-it-from-an-ai-agent-mcp)
- [Input](#input) · [Output](#output)
- [How it is counted](#how-it-is-counted)

## Quick start: one curl

Get a free Apify API token at
[console.apify.com/settings/integrations](https://console.apify.com/settings/integrations), then:

```bash
export APIFY_TOKEN=apify_api_...
curl -s -X POST \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
  -d '{"tickers": ["NVDA", "WMT", "HD", "MSFT"]}' \
  "https://api.apify.com/v2/acts/glitchbound~stock-hiring-trends/run-sync-get-dataset-items"
```

The response is a JSON array, one object per company. See [`sample-output.json`](sample-output.json).

## Quick start: Python

[`example.py`](example.py) uses only the standard library and writes a CSV:

```bash
python3 example.py --ticker NVDA --ticker WMT --ticker HD
python3 example.py inputs/fastest-growing.json      # every company, biggest 30-day gain first
```

## Use it from an AI agent (MCP)

Point any MCP client (Claude, ChatGPT, Cursor) at

```
https://mcp.apify.com/?tools=glitchbound/stock-hiring-trends
```

with the header `Authorization: Bearer <your Apify API token>`, then ask things like "which S&P 500
companies cut job postings the most this month?".

## Input

| Field | What it does |
|---|---|
| `tickers` | US tickers to return, for example `["NVDA", "WMT"]`. Leave empty to rank every company the index ties to a ticker. |
| `sortBy` | `change30Pct_desc` (default), `change30Pct_asc`, `change90Pct_desc`, `change90Pct_asc`, `openRoles_desc` or `opened30_desc`. |
| `minOpenRoles` | Leave out companies with fewer open roles today (default 50): small employers swing by large percentages. |
| `includeHistory` | Add a `history` list to each row: open, opened and closed roles on every day since `historyFrom`. |
| `maxResults` | Ceiling on rows returned (100 default, 2,000 max). |

## Output

One row per company:

| Field | Meaning |
|---|---|
| `ticker`, `tickers`, `exchange`, `company` | the listing and the employer behind it |
| `openRoles` | open postings on the company's own career site today |
| `openRoles7DaysAgo`, `openRoles30DaysAgo`, `openRoles90DaysAgo` | the same count back then, when the history reaches that far |
| `change7`, `change30`, `change90` and the `...Pct` versions | the difference, in roles and in percent |
| `opened30`, `closed30` | postings that appeared and disappeared in the last 30 days |
| `leadershipRoles`, `seniorRoles`, `juniorRoles`, `remoteRoles` | the open roles by level and work arrangement |
| `employers` | the career sites read, with their platform and URL |
| `historyFrom`, `asOf` | where the comparable history starts, and the day of the data |
| `matchedBy` | how the ticker was confirmed: the company's website, or its exact legal name |

## How it is counted

- Every posting on the company's own career site (Workday, Oracle, iCIMS, Greenhouse and 20 more applicant
  tracking systems) is read each night and kept with the day it appeared and the day it closed, so "30 days
  ago" is a count of real postings, not an estimate.
- When a company's count moves 30% or more in one day, that is almost always a change in how its site is
  read, so its history restarts after that day instead of showing a fake swing.
- A ticker is attached only when the company's website matches the official site listed for the ticker, or
  its exact legal name matches a listed issuer.
- Open postings are not hires. Not investment advice.

Priced per company row on Apify, with no subscription or contract.

## License

MIT, for the code in this repo. The data comes from the hosted Actor.
