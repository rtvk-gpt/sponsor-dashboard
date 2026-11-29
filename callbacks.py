"""Interactivity. Filters are the single source of truth; chart clicks write to the filters."""

from functools import lru_cache

from dash import Input, Output, State, ctx, html, no_update

import charts
import data
from theme import inr

FILTERS = [
    Input("f-date", "date"),
    Input("f-campaign", "value"),
    Input("f-industry", "value"),
    Input("f-owner", "value"),
]


@lru_cache(maxsize=64)
def _snap(date, camps, inds, owners):
    return data.snapshot(date, list(camps), list(inds), list(owners))


def snap(date, camps, inds, owners, use_campaign=True):
    t = lambda v: tuple(sorted(v or []))
    return _snap(date, t(camps) if use_campaign else (), t(inds), t(owners))


def _toggle(current, value):
    cur = list(current or [])
    return [v for v in cur if v != value] if value in cur else cur + [value]


def _kpi(title, value, sub=None, tone=""):
    return html.Div(
        [
            html.Div(value, className="kv"),
            html.Div(title, className="kt"),
            html.Div(sub, className="ks") if sub else None,
        ],
        className=f"kpi {tone}",
    )


def register(app):
    @app.callback(
        Output("f-campaign", "value"),
        Output("f-industry", "value"),
        Output("f-owner", "value"),
        Output("f-date", "date"),
        Input("g-campaign", "clickData"),
        Input("g-donut", "clickData"),
        Input("f-reset", "n_clicks"),
        State("d-dim", "value"),
        State("f-campaign", "value"),
        State("f-industry", "value"),
        prevent_initial_call=True,
    )
    def click_to_filter(bar_click, pie_click, _reset, dim, camps, inds):
        trig = ctx.triggered_id
        if trig == "f-reset":
            return [], [], [], data.event().history_end.date()
        if trig == "g-campaign" and bar_click:
            return (
                _toggle(camps, bar_click["points"][0]["customdata"]),
                no_update,
                no_update,
                no_update,
            )
        if trig == "g-donut" and pie_click:
            key = pie_click["points"][0]["customdata"]
            key = key[0] if isinstance(key, list) else key
            if dim == "originating_campaign_name":
                return _toggle(camps, key), no_update, no_update, no_update
            if dim == "industry":
                return no_update, _toggle(inds, key), no_update, no_update
        return (no_update,) * 4

    @app.callback(
        Output("kpis", "children"), Output("target-badge", "children"), *FILTERS
    )
    def kpis(date, camps, inds, owners):
        k = data.kpis(snap(date, camps, inds, owners))
        # Goals are event-wide; under a filter, show them as context only (no pass/fail colour).
        filtered = bool(camps or inds or owners)
        pct = lambda a, b: (
            (f"event goal {b}" if filtered else f"{a / b:.0%} of goal ({b})")
            if b
            else ""
        )
        tone = lambda a, b: (
            "" if filtered else "good" if a >= b else "warn" if a >= 0.75 * b else "bad"
        )
        return [
            _kpi("Brands reached", f"{k['reached']}"),
            _kpi("Meetings held", f"{k['meetings']}", "distinct brands"),
            _kpi(
                "Qualified brands",
                f"{k['qualified']}",
                pct(k["qualified"], k["qualified_goal"]),
                tone(k["qualified"], k["qualified_goal"]),
            ),
            _kpi(
                "Confirmed partnerships",
                f"{k['confirmed']}",
                pct(k["confirmed"], k["confirmed_goal"]),
                tone(k["confirmed"], k["confirmed_goal"]),
            ),
            _kpi(
                "Confirmed value",
                inr(k["confirmed_value"]),
                f"cash {inr(k['cash_value'])}",
                "hero",
            ),
            _kpi("Open pipeline", inr(k["pipeline_value"]), "proposed, not yet won"),
        ], f"Target: {k['target_version']}"

    @app.callback(Output("g-funnel", "figure"), *FILTERS)
    def funnel(*f):
        return charts.funnel(data.funnel(snap(*f)))

    @app.callback(Output("g-trend", "figure"), *FILTERS)
    def trend(date, camps, inds, owners):
        return charts.trend(data.trend(date, camps, inds, owners))

    @app.callback(Output("g-campaign", "figure"), Input("c-metric", "value"), *FILTERS)
    def campaign(metric, date, camps, inds, owners):
        df = data.campaign_table(snap(date, camps, inds, owners, use_campaign=False))
        return charts.campaign_bar(df, metric, camps)

    @app.callback(
        Output("g-donut", "figure"),
        Input("d-dim", "value"),
        Input("d-val", "value"),
        *FILTERS,
    )
    def donut(dim, val, *f):
        return charts.donut(snap(*f).opps, dim, val)

    @app.callback(
        Output("g-hist", "figure"),
        Input("h-bin", "value"),
        Input("h-mode", "value"),
        *FILTERS,
    )
    def hist(bin_k, mode, *f):
        return charts.deal_histogram(snap(*f).opps, bin_k, mode)

    @app.callback(Output("g-radar", "figure"), Input("r-camps", "value"), *FILTERS)
    def radar(selected, date, camps, inds, owners):
        df = data.campaign_table(snap(date, camps, inds, owners, use_campaign=False))
        return charts.radar(df, selected)

    @app.callback(Output("g-activity", "figure"), Input("a-by", "value"), *FILTERS)
    def activity(by, *f):
        return charts.activity_histogram(snap(*f).touches, by)

    @app.callback(Output("opp-table", "data"), *FILTERS)
    def table(*f):
        o = snap(*f).opps.sort_values("effective_at", ascending=False).copy()
        o["effective_at"] = o.effective_at.dt.strftime("%d %b %Y")
        return o.to_dict("records")
