"""Page layout. Component IDs here are the contract with callbacks.py."""

from dash import dash_table, dcc, html

import data
from theme import CAMPAIGN_SHORT

GRAPH_CFG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
    "toImageButtonOptions": {"format": "png", "scale": 2},
}


def card(title, body, controls=None, cls=""):
    head = html.Div(
        [
            html.H3(title),
            html.Div(controls, className="controls") if controls is not None else None,
        ],
        className="card-head",
    )
    return html.Div([head, body], className=f"card {cls}")


def graph(id_, h=320):
    return dcc.Loading(
        dcc.Graph(id=id_, config=GRAPH_CFG, style={"height": f"{h}px"}),
        type="dot",
        color="#4F3550",
    )


def filters():
    ev, brands = data.event(), data.raw()["Brands"]
    opt = lambda vals, fmt=str: [{"label": fmt(v), "value": v} for v in vals]
    return html.Div(
        [
            html.Div(
                [
                    html.Label("As of (end of day, IST)"),
                    dcc.DatePickerSingle(
                        id="f-date",
                        date=ev.history_end.date(),
                        display_format="DD MMM YYYY",
                        min_date_allowed=ev.history_start.date(),
                        max_date_allowed=ev.history_end.date(),
                    ),
                ],
                className="f",
            ),
            html.Div(
                [
                    html.Label("Campaign"),
                    dcc.Dropdown(
                        id="f-campaign",
                        options=opt(data.campaigns(), CAMPAIGN_SHORT.get),
                        multi=True,
                        placeholder="All campaigns",
                    ),
                ],
                className="f wide",
            ),
            html.Div(
                [
                    html.Label("Industry"),
                    dcc.Dropdown(
                        id="f-industry",
                        options=opt(sorted(brands.industry.unique())),
                        multi=True,
                        placeholder="All industries",
                    ),
                ],
                className="f wide",
            ),
            html.Div(
                [
                    html.Label("Brand owner"),
                    dcc.Dropdown(
                        id="f-owner",
                        options=opt(sorted(brands.owner_name.unique())),
                        multi=True,
                        placeholder="All owners",
                    ),
                ],
                className="f",
            ),
            html.Button("Reset", id="f-reset", className="btn"),
        ],
        className="filters",
    )


def kpi_row():
    return html.Div(id="kpis", className="kpis")


def table():
    cols = [
        ("brand_name", "Brand"),
        ("industry", "Industry"),
        ("originating_campaign_name", "Campaign"),
        ("stage", "Stage"),
        ("support_type", "Support"),
        ("proposed_value_inr", "Proposed ₹"),
        ("confirmed_value_inr", "Confirmed ₹"),
        ("owner_name", "Owner"),
        ("effective_at", "Last update"),
    ]
    money = {"type": "numeric", "format": {"specifier": ",.0f"}}
    return dash_table.DataTable(
        id="opp-table",
        page_size=10,
        sort_action="native",
        filter_action="native",
        columns=[
            {"name": n, "id": i, **(money if i.endswith("_inr") else {})}
            for i, n in cols
        ],
        style_as_list_view=True,
        style_header={
            "backgroundColor": "#4F3550",
            "color": "white",
            "fontWeight": 600,
            "border": "none",
        },
        style_cell={
            "fontFamily": "Inter, Segoe UI, Arial",
            "fontSize": 12,
            "padding": "6px 10px",
            "textAlign": "left",
            "border": "none",
            "borderBottom": "1px solid #EEE",
        },
        style_data_conditional=[
            {
                "if": {"filter_query": '{stage} = "partner_confirmed"'},
                "backgroundColor": "#EDF8EA",
            },
            {
                "if": {"filter_query": '{stage} = "lost" || {stage} = "withdrawn"'},
                "color": "#999",
            },
        ],
    )


def build():
    ev = data.event()
    seg = lambda id_, opts, val: dcc.RadioItems(
        id=id_, options=opts, value=val, inline=True, className="seg"
    )
    camp_opts = [{"label": CAMPAIGN_SHORT[c], "value": c} for c in data.campaigns()]
    return html.Div(
        [
            html.Header(
                [
                    html.Div(
                        [
                            html.H1("Sponsor Acquisition Dashboard"),
                            html.P(
                                f"{ev.event_name} · Bengaluru · records {ev.history_start:%d %b} – "
                                f"{ev.history_end:%d %b %Y} · values are reported INR, not bank receipts"
                            ),
                        ]
                    ),
                    html.Div(id="target-badge", className="badge"),
                ],
                className="top",
            ),
            filters(),
            kpi_row(),
            html.Div(
                [
                    card(
                        "Acquisition funnel · distinct brands", graph("g-funnel", 330)
                    ),
                    card("Progress vs target", graph("g-trend", 330)),
                ],
                className="grid g2",
            ),
            html.Div(
                [
                    card(
                        "Campaign performance",
                        graph("g-campaign", 330),
                        dcc.Dropdown(
                            id="c-metric",
                            clearable=False,
                            value="confirmed_value",
                            style={"width": 190},
                            options=[
                                {"label": l, "value": v}
                                for v, l in [
                                    ("reached", "Brands reached"),
                                    ("positive", "Positive responses"),
                                    ("meetings", "Meetings held"),
                                    ("qualified", "Qualified brands"),
                                    ("confirmed", "Confirmed deals"),
                                    ("confirmed_value", "Confirmed value"),
                                    ("avg_deal", "Avg deal size"),
                                    ("response_rate", "Response rate"),
                                    ("meeting_rate", "Meeting rate"),
                                    ("win_rate", "Win rate (of proposals)"),
                                ]
                            ],
                        ),
                    ),
                    card(
                        "Pipeline mix",
                        graph("g-donut", 330),
                        [
                            dcc.Dropdown(
                                id="d-dim",
                                clearable=False,
                                value="stage",
                                style={"width": 130},
                                options=[
                                    {"label": "Stage", "value": "stage"},
                                    {"label": "Industry", "value": "industry"},
                                    {
                                        "label": "Campaign",
                                        "value": "originating_campaign_name",
                                    },
                                    {"label": "Support", "value": "support_type"},
                                ],
                            ),
                            seg(
                                "d-val",
                                [
                                    {"label": "Count", "value": "count"},
                                    {
                                        "label": "Proposed ₹",
                                        "value": "proposed_value_inr",
                                    },
                                    {
                                        "label": "Confirmed ₹",
                                        "value": "confirmed_value_inr",
                                    },
                                ],
                                "count",
                            ),
                        ],
                    ),
                ],
                className="grid g2",
            ),
            html.Div(
                [
                    card(
                        "Deal size distribution",
                        graph("g-hist", 300),
                        [
                            html.Span("bin ₹k", className="lbl"),
                            dcc.Slider(
                                id="h-bin",
                                min=10,
                                max=50,
                                step=5,
                                value=25,
                                marks=None,
                                tooltip={"placement": "bottom"},
                                className="slider",
                            ),
                            seg(
                                "h-mode",
                                [
                                    {"label": "Stack", "value": "stack"},
                                    {"label": "Overlay", "value": "overlay"},
                                ],
                                "stack",
                            ),
                        ],
                    ),
                    card(
                        "Campaign shape (each axis scaled to the best campaign = 100)",
                        graph("g-radar", 300),
                        dcc.Dropdown(
                            id="r-camps",
                            options=camp_opts,
                            multi=True,
                            style={"minWidth": 260},
                            value=[
                                "Creator Network Referrals",
                                "Warm Partner Introductions",
                                "Brand Discovery Email",
                            ],
                        ),
                    ),
                ],
                className="grid g2",
            ),
            card(
                "Weekly outreach activity",
                graph("g-activity", 280),
                seg(
                    "a-by",
                    [
                        {"label": "By campaign", "value": "campaign"},
                        {"label": "By event type", "value": "event"},
                    ],
                    "campaign",
                ),
            ),
            card(
                "Opportunities (latest state at the selected date)",
                table(),
                cls="table-card",
            ),
            html.Footer(
                "Fictional RISA dataset. Each history uses its latest version on or before the selected "
                "date; duplicate import rows are removed. Campaign attribution is observational."
            ),
        ],
        className="page",
    )
