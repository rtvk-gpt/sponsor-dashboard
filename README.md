# CampusFest 2026 Sponsorship Dashboard

Ritvik Gupta · RISA Labs Growth APM assignment · Challenge B, Bengaluru

The dashboard tracks sponsorship from outreach to collection against a **₹12.8L pre-festival cash target**. It combines a sponsorship funnel, campaign comparisons, and a working plan with budgets, tasks, and a collections ledger. The **Ask the data** assistant can explain the numbers and propose changes for you to approve.

[Live dashboard](https://campusfest-sponsor-dashboard-production.up.railway.app/hub) · [Strategy deck](23165060_Ritvik_RisaLabs.pdf) · [Offline dashboard](sponsor_dashboard.html) · [Sample dataset](data/Sponsor_Dataset_1.xlsx)

## Try the demo

1. Set the timeline to **5 Apr 2026** and open **Execution**. Click **Simulate receipts** and check the flagged entries in the ledger.
2. Open **Ask the data**, choose **Cash gap**, and send the question. Check the calculation against the dashboard and confirm a proposed task. Use **Follow-up** to ask which tasks were saved and who owns them.
3. In **Update an opportunity**, move a negotiating deal to **Partner confirmed**, effective on the selected date. Compare the KPI and forecast, then send **After an edit** to see which figures the assistant reads.
4. Send **Missing data**. The expected answer is that the workbook contains no attendee data or evidence of causal footfall uplift.

If hosted chat is enabled, select **Server secret** and enter the access code if one was shared. Otherwise, select **Encrypted vault** and use your own provider key. Groq supports the default `openai/gpt-oss-120b` model and dashboard tool calls. [Groq model documentation](https://console.groq.com/docs/model/openai/gpt-oss-120b)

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

For local AI chat, copy `.env.example` to `.env` and set `GROQ_API_KEY` or `ANTHROPIC_API_KEY`. Run `set -a; source .env; set +a` before starting the server. On Railway, set the key as a service variable. Set `REVIEW_ACCESS_CODE` to limit hosted chat to reviewers with the code. [Groq key setup](https://console.groq.com/docs/quickstart)

If Groq works from the server but fails in the browser vault, use **Server secret** to bypass browser cross-origin restrictions. A 401 from Groq indicates a credential problem. A 429 means the request or token limit was reached. [Groq errors](https://console.groq.com/docs/errors)

To rebuild the offline file after changing the workbook, run `python standalone/build_html.py sponsor_dashboard.html`.

## Strategy and data

- **Target.** Base: 160 prospects × 40% × 62.5% × 40% = 16 signed deals. At ₹1L each and 80% collection, that yields **₹12.8L**. Stretch: 20 × ₹1L × 90% = **₹18L**. Downside: 12 × ₹95k × 70% = **₹7.98L**. Conversion and collection rates are planning assumptions.
- **Priorities.** The Cash-Weighted Effort-Impact framework divides projected cash by pilot team-days. Using 6, 6, 5, and 3 pilot days, the scores are ₹80k/day for creator sampling, ₹66.7k for alumni introductions, ₹64k for priced inbound, and ₹26.7k for revival. Cold outreach was cut after 0 wins across 15 historical proposals. The rollout budget is ₹50k and the staffing allocation is 22 team-days.
- **Measurement.** The dashboard deduplicates the fictional workbook, shifts its timeline to 2026, and uses the latest record available on each selected date. The forecast adds bank-matched receipts, 80% of signed unpaid cash, and 80% of the probability-weighted live pipeline. Open deals with no stage change in 14 days contribute zero.

### Research sources

- The fictional RISA workbook supplies the campaign history, deal sizes and conversion data. [Original workbook](data/Sponsor_Dataset_1.xlsx)
- Amrita’s Dastaan brochure supplies a public sponsorship asking-price benchmark. [Dastaan brochure](https://webfiles.amrita.edu/2023/10/amrita-bengaluru-national-level-multifest-dastaan-2023-brochure.pdf)
- IIM Bangalore’s Perfios–Anumati case competition is an example of industry support for a student challenge. [IIM Bangalore announcement](https://www.iimb.ac.in/cdpg-announces-national-student-case-competition-2026)
- Karnataka’s GCC policy provides context for the Bengaluru market choice. Regalia’s reported participation is a festival-scale benchmark. [Karnataka GCC policy](https://registration.eitbt.karnataka.gov.in/gcc/register) · [Regalia report](https://education21.in/abbs-bengalurus-regalia-2026-sees-an-impressive-footfall-attracts-2000-students/)

## Stack and limits

Python, pandas and openpyxl process the workbook. Plotly and Dash power the charts. The Flask proxy connects to Groq or Anthropic. The live deployment uses Railway’s trial workspace. Claude assisted with development and documentation. The AI subscription tier was not recorded.

**Reused** the RISA workbook and open-source libraries. **Modified** the demo timeline and added the campaign plan, ledger, forecast and browser-side data tools that ground the chatbot at runtime. **Verified** that opportunity edits update the confirmed KPI and that tasks and edits survive reload. Chat transport and tool use were tested with mocked provider responses.

Edits are stored in the current browser and can be exported as JSON. Spend is entered manually. Receipts can be entered manually or simulated for the demo. The workbook has no attendee-level data for estimating campaign impact.
