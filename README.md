# CampusFest 2026 Sponsorship Dashboard

Ritvik Gupta · RISA Labs Growth APM assignment · Challenge B, Bengaluru

The dashboard tracks sponsorship from outreach to collection against a **₹12.8L pre-festival cash target**. It combines a sponsorship funnel, campaign comparisons, and a working plan with budgets, tasks, and a collections ledger. The **Ask the data** assistant can explain the numbers and propose changes for you to approve.

[Live dashboard](https://campusfest-sponsor-dashboard-production.up.railway.app/hub) · [Strategy deck](23165060_Ritvik_RisaLabs.pdf) · [Offline dashboard](sponsor_dashboard.html) · [Sample dataset](data/Sponsor_Dataset_1.xlsx)

## Try the demo

1. Set the timeline to **5 Apr 2026** and open **Execution** to compare bank-matched receipts with projected cash.
2. Click **Simulate receipts** to see how the forecast changes. The ledger labels those entries as simulated.
3. With chat configured, ask **“What’s the cash gap, and what should we do this week?”** Review the proposed tasks and click **Confirm** to save them.

For offline use, select **Download raw file** on GitHub and open `sponsor_dashboard.html` in your browser. The dashboard itself requires no API key.

## Run locally

Use Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

The full dashboard is served at `/hub`. The root path serves the original Dash analytics view.

For AI chat, copy `.env.example` to `.env` and set `GROQ_API_KEY` or `ANTHROPIC_API_KEY`. Run `set -a; source .env; set +a` before starting the server. The offline demo can also use a browser vault with a provider key and an internet connection.

To rebuild the offline file after changing the workbook, run `python standalone/build_html.py sponsor_dashboard.html`.

## Strategy and data

- **Target.** The base case assumes 160 prospects → 64 conversations → 40 proposals → 16 signed deals. At ₹1L per deal and 80% collection, that yields ₹12.8L.
- **Priorities.** The deck ranks creator sampling, alumni introductions, priced inbound packages, stalled-budget revival, and cold outreach by projected cash per pilot team-day. The plan allocates ₹50k and 22 team-days. The deck includes pilot thresholds and research notes on local pricing, sponsor categories, and attendance.
- **Measurement.** The dashboard deduplicates the fictional workbook, shifts its timeline to 2026, and uses the latest record available on each selected date. The forecast adds bank-matched receipts, 80% of signed unpaid cash, and 80% of the probability-weighted live pipeline. Open deals with no stage change in 14 days contribute zero.

## Stack and limits

Python, pandas, and openpyxl process the workbook. Plotly and Dash power the charts, and a Flask proxy connects the assistant to Groq or Anthropic. The repo includes a Render blueprint in `render.yaml`. Claude assisted with development and documentation.

Edits are stored in the current browser and can be exported as JSON. Spend is entered manually. Receipts can be entered manually or simulated for the demo. The workbook has no attendee-level data for estimating campaign impact.
