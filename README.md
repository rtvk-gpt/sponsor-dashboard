# CampusFest 2026 Sponsorship Dashboard

**Ritvik Gupta · RISA Labs Growth APM assignment · Challenge B · Bengaluru**

CampusFest is a sponsorship command centre for a fictional college festival. The strategy targets **₹12.8 lakh in cash collected before opening**. The dashboard connects outreach and signed deals to collections, campaign decisions, and tasks. Its embedded AI analyst reads the selected snapshot and can propose actions for approval.

[Live dashboard](https://campusfest-sponsor-dashboard-production.up.railway.app/hub) · [Three-slide strategy deck](23165060_Ritvik_RisaLabs.pdf) · [Offline dashboard](sponsor_dashboard.html) · [Original dataset](data/Sponsor_Dataset_1.xlsx)

| Submission component | What to review                                                                                                                                                    |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Strategy deck        | Bengaluru market rationale, cash target and funnel, five ranked bets, and pilot thresholds                                                                        |
| Working product      | **Overview** for the funnel and targets, **Campaigns** for comparisons, **Pipeline** for deal detail, and **Execution** for the forecast, ledger, plan, and tasks |
| Embedded AI          | **Ask the data** for grounded explanations, follow-ups, and proposed actions that require confirmation                                                            |
| Source and data      | The app code, reproducible HTML build, and the original fictional RISA workbook                                                                                   |

## Reviewer walkthrough

1. Open the live dashboard, set the timeline to **5 Apr 2026**, and go to **Execution**. Click **Simulate receipts** and find the flagged entries in the ledger.
2. Open **Ask the data**, choose **Cash gap**, and send the question. Check the numbers against the dashboard and confirm a proposed task. Send **Follow-up** to ask which tasks were saved and who owns them.
3. In **Update an opportunity**, move a negotiating deal to **Partner confirmed** on the selected date. Compare the KPI and forecast, then send **After an edit** to check that the answer reflects the new snapshot.
4. Send **Missing data**. The assistant should explain that the workbook has no attendee data or evidence that creator sampling caused footfall.
5. Reload the page. The confirmed task and opportunity edit persist in the same browser. The workspace can also be exported and imported as JSON.

The live demo uses **Groq** in **Server secret** mode. Select that mode in chat settings if your browser remembers a different one. The dashboard can be browsed without a reviewer API key. To use the offline copy, choose **Download raw file** on GitHub and open `sponsor_dashboard.html` locally. Offline analytics and edits work without a connection. AI chat needs a connection and a provider key in **Encrypted vault** mode. [Groq model documentation](https://console.groq.com/docs/model/openai/gpt-oss-120b)

## Architecture

```mermaid
flowchart LR
    Workbook["Fictional RISA workbook"] --> Data["data.py<br/>Load, deduplicate, prepare dates"]
    Data --> Dash["Dash view at /<br/>Python snapshots and Plotly charts"]
    Data --> Build["standalone/build_html.py"]
    Template["standalone/template.html<br/>UI, analytics, workspace, chat tools"] --> Build
    Plotly["Plotly.js"] --> Build
    Build --> Hub["Browser dashboard<br/>/hub or sponsor_dashboard.html"]
    Hub <--> Storage["Browser localStorage<br/>Plans, tasks, receipts, opportunity edits"]
    Hub <-->|"Messages and tool results"| Proxy["Flask proxy<br/>/api/llm/chat"]
    Proxy <--> Provider["Groq or Anthropic"]
```

### Runtime paths

| Path                     | Responsibility                                                                                                                                                                                                 |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `/`                      | Dash renders a server-backed analytics view. Python callbacks compute snapshots and Plotly figures for the selected date and filters.                                                                          |
| `/hub`                   | Flask serves the full interactive dashboard. On the first request, it generates and caches `standalone/dist/sponsor_dashboard_2026.html` if that file is absent.                                               |
| `sponsor_dashboard.html` | Tracked output from the same build, with the workbook payload and Plotly.js embedded.                                                                                                                          |
| `GET /api/llm/providers` | Reports configured provider names and whether chat requires a review code.                                                                                                                                     |
| `POST /api/llm/chat`     | Sends chat requests to Groq or Anthropic with a server-owned system prompt. The proxy checks the origin, applies a per-IP rate limit and output token cap, and reads provider keys from environment variables. |

### Repository map

| File or directory                                                                                    | Responsibility                                                                                                                                         |
| ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [app.py](app.py)                                                                                     | Creates the Dash app, attaches the layout and callbacks, and exposes the Flask server to Gunicorn.                                                     |
| [data.py](data.py)                                                                                   | Loads workbook sheets, deduplicates records using stable IDs, and implements Python snapshots, funnel metrics, campaign summaries, and trends.         |
| [layout.py](layout.py), [callbacks.py](callbacks.py)                                                 | Define and update the root Dash view, including filters, KPI cards, charts, and the opportunities table.                                               |
| [charts.py](charts.py), [theme.py](theme.py), [assets/style.css](assets/style.css)                   | Build Python Plotly figures and define formatting, colours, and the Dash page styles.                                                                  |
| [standalone/template.html](standalone/template.html)                                                 | Implements the full browser dashboard, including JavaScript snapshots, charts, workspace persistence, forecast, chatbot tools, and confirmation cards. |
| [standalone/build_html.py](standalone/build_html.py)                                                 | Serializes the cleaned workbook and embeds it with Plotly.js and the template in one HTML file.                                                        |
| [llm_proxy.py](llm_proxy.py)                                                                         | Registers the hub and chat routes, applies the server prompt, and forwards requests to the selected provider.                                          |
| [data/](data/), [offline HTML](sponsor_dashboard.html), [strategy PDF](23165060_Ritvik_RisaLabs.pdf) | Supply the input data, generated demo, and presentation deliverable.                                                                                   |
| [requirements.txt](requirements.txt), [Procfile](Procfile), [render.yaml](render.yaml)               | Define Python dependencies, the Gunicorn entry point, and an alternative Render blueprint.                                                             |
| [.env.example](.env.example), [.gitignore](.gitignore)                                               | List local chat variables and exclude local secrets, bytecode, and generated hub files from Git.                                                       |
| [README.md](README.md)                                                                               | Submission guide, setup instructions, architecture, calculations, evidence, and limitations.                                                           |

### Data, state, and AI

- **Workbook to snapshot.** The loader reads event metadata, targets, brands, campaigns, interactions, qualification, opportunities, and opportunity history. For the bundled fictional data, it shifts the working timeline to 2026 at load time. The raw workbook is included for inspection. Each view uses records available by end of day in IST and the target version active on the selected date.
- **Edits to analytics.** The full dashboard overlays browser-saved opportunity versions on the embedded history. A new version takes effect on its selected date, and affected snapshots and KPIs are recomputed. Plans, tasks, and receipts are also stored locally and can be transferred by JSON.
- **Question to action.** The model requests tools such as `get_metrics`, `query_opportunities`, and `get_execution_state`. The browser runs those tools against its current snapshot and returns the results through the proxy. The model can propose tasks and plan updates. The browser saves a proposal when the reviewer selects **Confirm**. The conversation records that confirmation for follow-ups.
- **Chat configuration.** In hosted mode, provider keys stay in Railway service variables. An optional `REVIEW_ACCESS_CODE` gates hosted chat. In vault mode, the browser keeps the user’s provider key encrypted at rest and makes the provider request directly.

## Strategy and calculations

| Scenario | Signed deals and collection assumption                              | Cash before opening |
| -------- | ------------------------------------------------------------------- | ------------------: |
| Base     | 160 prospects × 40% × 62.5% × 40% → 16 deals at ₹1L × 80% collected |          **₹12.8L** |
| Stretch  | 20 deals at ₹1L × 90% collected                                     |            **₹18L** |
| Downside | 12 deals at ₹95k × 70% collected                                    |          **₹7.98L** |

The proposed conversion and collection rates are planning assumptions. The **Cash-Weighted Effort-Impact** framework divides projected cash by pilot team-days. Creator sampling scores ₹80k/day (₹4.8L ÷ 6), alumni introductions ₹66.7k/day (₹4L ÷ 6), priced inbound ₹64k/day (₹3.2L ÷ 5), and revival ₹26.7k/day (₹80k ÷ 3). Cold outreach was cut after zero wins across 15 historical proposals. The rollout allocates ₹50k and 22 team-days.

The dashboard’s operating forecast uses **bank-matched receipts + 80% of signed unpaid cash + 80% of the probability-weighted live cash pipeline**. The app estimates stage win probabilities from deals closed by the snapshot date, falling back to the overall historical win rate when fewer than three closed deals passed through a stage. Open deals more than 14 days from their last stage update, and open deals once the festival starts, are excluded from this forecast.

### Research sources

- The fictional RISA workbook supplies the campaign history, deal sizes, and conversion data. [Original workbook](data/Sponsor_Dataset_1.xlsx)
- Amrita’s Dastaan brochure supplies a sponsorship asking-price benchmark. [Dastaan brochure](https://webfiles.amrita.edu/2023/10/amrita-bengaluru-national-level-multifest-dastaan-2023-brochure.pdf)
- IIM Bangalore’s Perfios–Anumati case competition is an example of industry support for a student challenge. [IIM Bangalore announcement](https://www.iimb.ac.in/cdpg-announces-national-student-case-competition-2026)
- Karnataka’s GCC policy provides market context. Regalia’s reported participation provides a festival-scale benchmark. [Karnataka GCC policy](https://registration.eitbt.karnataka.gov.in/gcc/register) · [Regalia report](https://education21.in/abbs-bengalurus-regalia-2026-sees-an-impressive-footfall-attracts-2000-students/)

## Development and deployment

Use Python 3.10 or newer. Run these commands from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open `/hub` on the port printed at startup. The default is `8050`. For local chatbot testing, copy `.env.example` to `.env`, set `GROQ_API_KEY` or `ANTHROPIC_API_KEY`, then start the app with the variables exported.

```bash
set -a
source .env
set +a
python app.py
```

Rebuild the tracked offline file with `python standalone/build_html.py sponsor_dashboard.html`. To use a workbook with the same sheet and column schema, set `SPONSOR_XLSX` to its path before starting the app or building the HTML. If a local hub cache already exists, rebuild it with `python standalone/build_html.py standalone/dist/sponsor_dashboard_2026.html` to pick up template or data changes.

The live Railway service runs Gunicorn with the Flask entry point `app:server` on Railway’s assigned `PORT`. The service was deployed by uploading the source through Railway CLI. GitHub documentation pushes and Railway uploads are independent. Configure hosted chat keys in the Railway service variables. [Groq setup](https://console.groq.com/docs/quickstart)

## Verification and limitations

- **Reused:** the provided workbook and open-source Python, pandas, openpyxl, Dash, and Plotly tooling. **Adapted:** the demo dates, browser snapshots, forecast, ledger, campaign plan, and tool-backed AI workflow. Claude assisted with development and documentation. The Railway deployment was set up on a trial workspace. The AI subscription tier was not recorded.
- **Verified:** a saved opportunity change updates the confirmed KPI, and task and opportunity edits survive reload. Mock provider tests covered tool results, proposed tasks, confirmation, follow-ups, and changed data. A live Groq check returned 24 confirmed deals for 20 Apr 2026 using dashboard data.
- **Limits:** the workspace is per browser. Receipts are entered or explicitly simulated, and spend is entered manually. The dataset contains no attendee-level evidence for estimating causal campaign impact. AI answers depend on provider availability and quotas. Groq 401 errors indicate a credential problem, and 429 errors indicate a request or token limit. [Groq errors](https://console.groq.com/docs/errors)
