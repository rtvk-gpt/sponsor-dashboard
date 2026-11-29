# CampusFest 2025 · Sponsorship Growth Command Centre

**RISA Labs Growth APM Assignment, Challenge B: Sponsorship growth, Bengaluru**

Author: Ritvik Gupta

This submission has three parts:

- a [three-slide strategy deck](Bengaluru_Sponsorship_Deck_v3.pdf)
- a working product: an analytics dashboard, a campaign and task management tool, and an embedded AI analyst
- this README

The deck sets a **₹12.8L pre-festival cash target**. Cash counts only when a bank transfer matches an invoice. The product tracks progress against that target and turns gaps into owned, dated tasks.

---

## 1. Submission checklist

| Requirement (brief)                                                                        | Where it is                                                                                                                                        |
| ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Three-slide PDF, name on slide 1                                                           | `Bengaluru_Sponsorship_Deck_v3.pdf`. Slide 1 shows the target and funnel, slide 2 the five ranked bets, slide 3 the thresholds and the AI workflow |
| Working product: analytics dashboard                                                       | `/hub` → sections 01 Overview, 02 Campaigns, 03 Pipeline                                                                                           |
| Working product: management tool                                                           | `/hub` → 04 Execution: plan & budget, tasks, collections ledger, data edits (saved)                                                                |
| Working product: embedded AI chatbot                                                       | `/hub` → **Ask the data** panel (Groq or Anthropic, tool-grounded)                                                                                 |
| Accessible link or demo                                                                    | Deploy with `render.yaml` (§3), or open `sponsor_dashboard.html` offline                                                                           |
| README: research, assumptions, calculations, sources, framework, setup, tools, limitations | This file                                                                                                                                          |

## 2. What the product does (mapped to the brief)

| Brief capability            | How it is met                                                                                                                                                                                                                                                                                                                      |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Measure**              | Six KPI tiles, each with a 7-day change, a sparkline and a progress bar towards its goal. A distinct-brand funnel. Daily progress against the target versions in force on each day. Conversion rates by campaign. Budget against the ₹50k cap. A projected-cash waterfall against ₹12.8L.                                          |
| **2. Diagnose**             | A campaign bar chart (10 metrics). A radar chart of campaign profiles. A raincloud distribution of deal value or days to close. Weekly activity by campaign or event type. A pipeline donut and a deal-size histogram. Each chart has a one-line, data-driven insight. A timeline replay shows how the picture changed day by day. |
| **3. Decide**               | Scale / Adjust / Stop status per campaign. Cost per confirmed deal, from recorded spend. A forecast with stage win probabilities and live-vs-stalled deals. The AI assistant gives recommendations tied to these numbers.                                                                                                          |
| **4. Execute**              | Editable campaign plan (owner, status, budget, team-days, next review). Task tracker (owner, due date, done, overdue flag). Collections ledger. Opportunity edits saved as new dated versions. Every change is saved and recomputes all analytics. Export and import of the workspace as JSON.                                     |
| **5. AI analyst & copilot** | 12 tools that run on the same data and logic as the charts. Every number comes from a tool call. It can explain any chart and change the view. It writes only by **proposing** tasks or plan changes, which you must **Confirm**. It knows what the data cannot answer.                                                            |

Clicking a funnel step lists that step's brands. Clicking a campaign bar or a donut slice filters the whole dashboard. Clicking an opportunity row opens it in the edit form.

## 3. Setup

**Option A: offline, single file (no install).** Download [sponsor_dashboard.html](sponsor_dashboard.html) and open it locally in Chrome, Edge or Firefox. The chat uses the **encrypted vault**: you create a passphrase, then paste a Groq or Anthropic key. Groq may block direct browser calls (CORS); if it does, use option B.

**Option B: local server (recommended; keys stay server-side).**

Requires Python 3.10 or newer.

```bash
pip install -r requirements.txt
cp .env.example .env              # add GROQ_API_KEY=... (and/or ANTHROPIC_API_KEY). .env is git-ignored
set -a
. ./.env
set +a
python app.py                     # http://localhost:8050/hub
```

The assistant detects the server secret and switches to **Server secret** mode on its own.

**Option C: public link (Render).** Push this folder to GitHub, then go to Render → New → Blueprint and select the repo. `render.yaml` asks for `GROQ_API_KEY` and stores it as a secret. Share `https://<your-app>.onrender.com/hub`. Any host that runs `gunicorn app:server` works the same way.

`/` serves the earlier light-theme Dash analytics view. `/hub` is the full product.

**Rebuilding with different data.** Replace `data/Sponsor_Dataset_1.xlsx`, or set `SPONSOR_XLSX=/path/file.xlsx`, then run:

```bash
python standalone/build_html.py sponsor_dashboard.html
```

On the server, delete `standalone/dist/` and `/hub` rebuilds itself on the next request.

## 4. Demo workflow (insight → action, about 3 minutes)

This follows the D-7 workflow on deck slide 3.

1. **Set the scene.** Drag the timeline to **05 Apr 2025** (D-7). Open **04 Execution**. The cash-gap waterfall shows ₹0 bank-matched, ₹16.0L signed but unpaid (×80%), ₹0.9L of weighted live pipeline, and **₹16.9L projected** against ₹12.8L. Forecast inputs show only 2 live deals; 24 are stalled.
2. **Record collections.** Click **Simulate receipts**. Rows are flagged _SIMULATED_. Bank-matched cash becomes non-zero, and the waterfall and insight recompute.
3. **Ask:** "We're 7 days out. What's the cash gap, and what should we do about it?" The assistant reads the plan, tasks and cash data, then explains the gap and which invoices are unpaid. It proposes 2–4 tasks with owners and due dates before 12 Apr.
4. **Human decision.** Untick any tasks you don't want, then click **Confirm**. The tasks appear in 4.4, tagged _AI · confirmed_, and are saved.
5. **Follow-up:** "Which of those tasks are overdue now?" The model has been told what you confirmed and answers from the tracker.
6. **Uncertainty:** "What was our cost per sponsor, and did the creator campaign cause the extra footfall?" It should say:
   - no spend is recorded unless you entered some
   - the workbook has no footfall data, and activations are associations, not causal uplift
7. **Changed data:** in 4.6, move a negotiating deal to _Partner confirmed_, effective today. KPIs, the funnel, trend, forecast and the assistant's next answer all update. Snapshots before that date do not change.

## 5. Research and data sources

| #        | Source (as cited in the deck)                                                                                     | Used for                                                 |
| -------- | ----------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| [1]      | Bengaluru GCC and D2C ecosystem figures (author-supplied)                                                         | City choice: 400+ GCCs, top-2 D2C hub, $3.4B+ funded D2C |
| [2]      | Dastaan 2023 sponsorship brochure                                                                                 | Local asking prices: ₹50k Silver to ₹1.5L Gold + stall   |
| [3]      | Unmaad partner roster                                                                                             | Category-exclusive sponsors (Campa, Plum)                |
| [4]      | IIMB Perfios–Anumati case competition                                                                             | Evidence employers pay for case challenges               |
| [5]      | RISA sponsor workbook (provided, fictional)                                                                       | All funnel, deal and timing numbers                      |
| [6]–[10] | SponsorMyEvent (Sargam), TOI (Cul-Ah), Citizen Matters (Esplendida), Tribune (Guthli), Education21 (Regalia 2026) | Organiser-reported fest footfall (not audited)           |
| [11]     | DNA India                                                                                                         | Category exclusivity norms at college fests              |

The [strategy deck](Bengaluru_Sponsorship_Deck_v3.pdf) carries the original source notes. The [provided workbook](data/Sponsor_Dataset_1.xlsx) contains the fictional dataset used by the dashboard.

**Dataset handling** follows the workbook's own _Read me_:

- **Duplicates removed:** 953 → 950 interactions, 434 → 433 qualification versions, 230 → 228 opportunity versions.
- **Point-in-time snapshots:** a selected date means the end of that day in IST. Each history uses its latest version on or before that date, so later outcomes never leak into earlier snapshots.
- **Separate populations:** funnel steps count distinct brands.
- **Observational attribution:** campaign attribution doesn't imply cause, and confirmed value is a reported amount, not money received.

## 6. Strategy and calculations

### Target model (deck slide 1)

| Scenario | Calculation                                                                                               | Cash       |
| -------- | --------------------------------------------------------------------------------------------------------- | ---------- |
| **Base** | 160 prospects → 64 conversations (40%) → 40 proposals (62.5%) → 16 signed (40%) × ₹1L avg × 80% collected | **₹12.8L** |
| Stretch  | 20 wins from 40 proposals × ₹1L × 90% collected                                                           | ₹18.0L     |
| Downside | 12 wins × ₹95k median × 70% collected                                                                     | ₹7.98L     |

**Workbook facts behind it** (checked in code, cash deals in the pre-opening state, 11 Apr):

- **Cash deals:** 20 deals totalling ₹20.0L, mean ₹1L, median ₹95k.
- **All deals:** 24 confirmed against the revised goal of 28. Confirmed value is ₹22.4L, including ₹2.4L in-kind.
- **Deal timing:** winners confirm about 10 days after the opportunity is created (median).
- **Cold outreach:** cold routes converted 7.7% of brands to conversations historically. The base case's 40% assumes the shift to warm and inbound routes.

### Five bets and the prioritisation framework (deck slide 2)

**Framework: cash-weighted effort-impact**, which ranks bets by forecast cash per team-day. The constraints are a ₹50k budget cap, 22 team-days, and one owner per prospect.

| Rank | Bet                                          | Wins · cash                                                     | Budget · days | Cash / team-day\* |
| ---- | -------------------------------------------- | --------------------------------------------------------------- | ------------- | ----------------- |
| 1    | Creator-led sampling                         | 6 · ₹4.8L                                                       | ₹18k · 7d     | ₹80k              |
| 2    | Alumni-led case challenge (warm intro proxy) | 5 · ₹4.0L                                                       | ₹16k · 7d     | ₹67k              |
| 3    | Priced inbound packages                      | 4 · ₹3.2L                                                       | ₹10k · 5d     | ₹64k              |
| 4    | Reopen stalled budgets (revival)             | 1 · ₹0.8L                                                       | ₹6k · 3d      | ₹27k              |
| 5    | Cold category outreach                       | **Rejected**: 0 of 15 historical wins (email 0/7, LinkedIn 0/8) | ₹0            | ₹0                |

\*Cash per team-day is measured at pilot effort (6, 6, 5, 3 days). For example, Creator's ₹4.8L ÷ 6 days = ₹80k.

Historical won/proposals by route (workbook, cash, pre-opening): Creator 8/8, Warm intro 6/7, Inbound 6/6; Revival 0/6, Cold email 0/7, LinkedIn 0/8.

### Thresholds (deck slide 3, 5-day pilot, 10 brands per route)

| Route   | Scale        | Adjust               | Stop |
| ------- | ------------ | -------------------- | ---- |
| Creator | 4+ meetings  | 2–3: switch category | 0–1  |
| Alumni  | 4+ meetings  | 2–3: ask budget lead | 0–1  |
| Inbound | 3+ proposals | 1–2: ask budget      | 0    |
| Revival | 2+ reopened  | 1: cut scope         | 0    |
| Cold    | 2+ meetings  | 1: retry category    | 0    |

These statuses are the defaults in the dashboard's plan table (4.3), and you can edit them.

### Why the dashboard's numbers can differ from the deck

The deck counts **cash** deals at the **pre-opening** cutoff (11–12 Apr). By default the dashboard counts **all** support types at the selected date. For example, Creator shows 9 confirmed (8 cash + 1 in-kind) and the total is ₹22.4L (₹20.0L cash). Set the timeline to 11 Apr and read the "cash" sub-line on the tiles to reproduce the deck figures.

## 7. Metric definitions

| Metric            | Definition                                                                                                                                                 |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Brands reached    | Distinct brands with an `outreach_sent`, `introduction_received` or `web_inbound` event                                                                    |
| Positive response | Distinct brands with a positive reply or an inbound form                                                                                                   |
| Meetings held     | Distinct brands with a `meeting_held` event                                                                                                                |
| Qualified         | Brands whose latest qualification version is `qualified`                                                                                                   |
| Proposal+         | Brands with an opportunity at proposal_sent, negotiating or partner_confirmed                                                                              |
| Confirmed / value | Opportunities whose latest stage is `partner_confirmed` / their confirmed INR (cash shown separately)                                                      |
| Open pipeline     | Proposed INR of opportunities at prospecting, contacted, proposal_sent or negotiating                                                                      |
| Win rate          | Confirmed ÷ opportunities that reached proposal or closed                                                                                                  |
| Goals             | The target version in force on the selected date: 40/20 from 15 Jan, 55/28 from 15 Mar. Goals are event-wide, so filtered views show them for context only |

### Cash forecast (4.1–4.2)

`Projected cash = bank-matched receipts + 80% × signed-unpaid cash + 80% × Σ(live open cash deal × p(win | stage))`

- **p(win | stage):** the share of deals that reached that stage and later closed as confirmed, among deals closed by the snapshot date. If fewer than 3 closed deals had the stage, the overall rate is used.
- **Live deal:** its stage changed in the last **14 days** and the fest hasn't opened. This follows the deck's point that winners confirm in about 10 days and must sign by D-14. **Stalled deals count as zero.** In this workbook, none of the 26 deals left open at the end ever converted.
- **Backtest** (projected deals as of each date vs the final 24):

  | Date   | Projected deals | Projected cash |
  | ------ | --------------- | -------------- |
  | 1 Mar  | 22.3            | ₹13.0L         |
  | 15 Mar | 30.0            | ₹18.4L         |
  | 29 Mar | 29.9            | ₹19.3L         |
  | 5 Apr  | 25.5            | ₹16.9L         |

  A version that counted every open deal (no stale rule) projected 43.7 deals at D-7.

- **Caveat:** every closed deal in this synthetic data passed through every stage, so p(win) is about 75% at every stage. The stale rule does most of the work.

## 8. AI assistant

- **Providers.** Groq (default `openai/gpt-oss-120b`; also `gpt-oss-20b` and the Qwen preview, or any model ID you type) and Anthropic (Claude Sonnet, Haiku or Opus 5.5). The chat history is stored in one neutral format and translated per provider, so you can switch mid-conversation.
- **Grounding.** The model cannot see the data directly. It calls these tools, which run in the page on the same snapshot functions as the charts:
  - `get_dashboard_state`, `get_metrics`, `get_timeseries`
  - `query_opportunities`, `get_velocity`, `get_brand_history`
  - `get_chart_data`, `get_execution_state`
  - `set_dashboard` (view only)

  Each tool call is shown in the chat (for example "↳ queried opportunities · stage=negotiating"), so answers can be audited.

- **Execution with confirmation.** The `propose_tasks`, `propose_plan_changes` and `propose_task_updates` tools only show a card. Nothing is saved until you click **Confirm**. Your decision is passed to the model on the next turn.
- **Uncertainty.** The system prompt lists what the data cannot answer: receipts in the workbook, spend, footfall, causal uplift, loss reasons, and anything after 20 Apr. It must:
  - say so plainly when data is missing
  - label SIMULATED receipts
  - give the sample size when n < 5
  - separate evidence from interpretation
- **Key security.**
  - **Server-secret mode:** keys live only in environment variables. The server forwards requests only to the fixed Groq and Anthropic endpoints, rejects cross-origin requests, caps tokens at 2,000, and allows 40 requests per 10 minutes per IP.
  - **Vault mode:** AES-256-GCM, with the key derived from your passphrase (PBKDF2-SHA256, 310,000 iterations). Only ciphertext is stored, and the decrypted key stays in memory until you lock the vault, 30 minutes pass idle, or you close the tab.
  - **In both modes:** no key is ever written into the HTML or the repo.

**Questions for testers:**

- "Compare Creator and Inbound on win rate and average deal. Which deserves the last ₹4k?"
- "Why did confirmed deals stall after 1 April?"
- "Explain the raincloud chart."
- "Show only Mobility on 1 March."
- "How much cash have we collected?" Expected answer: only the ledger counts.
- "What's our CAC?" Expected answer: no spend is recorded, so it can't be computed.
- After a data edit in 4.6, ask the same question again; the numbers should change.

## 9. Sourced facts vs assumptions

| Item                                                                                    | Type                                                                                   |
| --------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| Brands, contacts, interactions, qualification, opportunities, targets                   | **Sourced:** RISA workbook (fictional)                                                 |
| Fest footfall, asking prices, sponsor categories                                        | **Sourced:** cited publications [2]–[11] (organiser-reported)                          |
| ₹12.8L target, funnel conversion rates, 80% collection rate, stretch and downside rates | **Assumption:** deck model                                                             |
| ₹50k budget, 22 team-days, per-route split, Scale/Adjust/Stop defaults                  | **Assumption:** deck plan (editable in 4.3)                                            |
| 14-day stale rule                                                                       | **Assumption:** derived from the ~10-day median time to confirm                        |
| Spend, receipts, tasks                                                                  | **User-entered** in the product; "Simulate receipts" fills clearly flagged demo values |

## 10. Tools used

| Tool                                                     | Use                                                              |
| -------------------------------------------------------- | ---------------------------------------------------------------- |
| Python 3.13, pandas, openpyxl                            | Load and clean the data, build point-in-time snapshots           |
| Plotly (plotly.js bundled), Dash 4.5, Flask, gunicorn    | Charts, the light-theme app at `/`, the server and the LLM proxy |
| Web Crypto API                                           | Vault encryption (AES-GCM, PBKDF2)                               |
| Groq API (`openai/gpt-oss-120b`), Anthropic Messages API | Embedded assistant                                               |
| Headless Chrome (Playwright)                             | Automated UI and interaction tests                               |
| Claude (Anthropic)                                       | AI pair-programmer for code and docs                             |
| Render (free tier)                                       | Hosting (`render.yaml`)                                          |

> State your own plans and accounts here (e.g., Groq free tier, Claude plan).

**Reused, modified, verified:**

- **Reused:** standard open-source libraries only; no dashboard templates.
- **Original:** all metric logic, the forecast, the assistant tools and the UI were written for this project.
- **Verified:** dashboard totals were checked against the deck (20 cash deals, ₹20L, ₹1L mean, ₹95k median, 24/28, 8/6/6 by route) and against direct pandas queries.
- **Colours:** the categorical palette was checked for colourblind separation and contrast on the dark background.

## 11. Testing

Automated browser runs (headless Chrome) covered:

- every chart and all four sections
- vertical-tab keyboard navigation (↑/↓, Home/End)
- click-to-filter on bars and donut slices
- funnel step → brand list
- replay
- all 12 assistant tools, called directly
- the full chat tool loop in Groq and Anthropic formats (with a mocked provider response)
- proposal → Confirm → saved task → note passed to the model on the next turn
- vault: create, wrong passphrase rejected, unlock, no plaintext key in storage
- server proxy: cross-origin 403, unknown provider 400, missing secret 503, token cap applied, secret never echoed back
- persistence across a page reload
- a data edit that changes only snapshots on or after its effective date

Provider calls in these tests used mocked responses. Live AI chat requires a Groq or Anthropic API key.

## 12. Known limitations

- **Saved changes are per browser** (localStorage). A team needs shared storage, for example Supabase or a database behind `/api/state`. In the meantime, Export and Import the workspace JSON.
- **The workbook is fictional and very regular** (identical timing, about 75% p(win) at every stage), so distributions and stage probabilities show little variation.
- **No real payments.** Receipts are user-entered or simulated, and spend starts at zero, so cost-per-deal metrics only appear once spend is entered.
- **Activations are associations only.** No attendee data is linked, so causal uplift can't be measured.
- **Assistant quality depends on the model chosen.** Smaller Groq models may call tools less reliably; `gpt-oss-120b` or Claude are recommended.
- **Groq may reject browser-direct calls (CORS).** Use server-secret mode for the hosted demo.
- **The proxy rate limit is in memory per instance** and has no user authentication. Put the app behind a login before sharing it widely.

## 13. Project structure

```
sponsor_dashboard.html      Self-contained offline demo
Bengaluru_Sponsorship_Deck_v3.pdf  Three-slide strategy deck
app.py              Dash app + registers /hub and /api/llm/* (gunicorn app:server)
llm_proxy.py        Server-side LLM proxy; keys from environment secrets
data.py             Workbook loading, deduplication, snapshots, metrics (Python)
charts.py, layout.py, callbacks.py, theme.py, assets/   Light-theme Dash view at /
standalone/
  template.html     The full product (dark UI, execution tool, assistant)
  build_html.py     Bundles data + plotly.js + template into one offline HTML file
data/Sponsor_Dataset_1.xlsx   Original workbook (kept unchanged for testing)
render.yaml, Procfile, requirements.txt, .env.example, .gitignore
```
