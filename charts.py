"""Pure figure builders: DataFrame in, plotly Figure out. No Dash imports."""

import pandas as pd
import plotly.graph_objects as go

from theme import (
    CAMPAIGN_COLORS,
    CAMPAIGN_SHORT,
    GREEN,
    INDUSTRY_COLORS,
    MUTED,
    PLUM,
    STAGE_COLORS,
    STAGE_ORDER,
    inr,
    label,
)

ACTIVE_OUTLINE = dict(color=PLUM, width=2)


def _empty(msg="No data for this selection"):
    fig = go.Figure()
    fig.add_annotation(text=msg, showarrow=False, font=dict(color=MUTED))
    fig.update_xaxes(visible=False).update_yaxes(visible=False)
    return fig


def funnel(df: pd.DataFrame) -> go.Figure:
    if df.brands.sum() == 0:
        return _empty()
    ramp = ["#D8C6D8", "#B596B4", "#8E6A8C", "#6B4A6C", PLUM, GREEN]
    fig = go.Figure(
        go.Funnel(
            y=df.step,
            x=df.brands,
            marker=dict(color=ramp),
            textinfo="value+percent previous",
            textfont=dict(color="white"),
            connector=dict(fillcolor="#F3EFF3", line=dict(width=0)),
            hovertemplate="<b>%{x}</b> brands<br>%{y}<br>%{percentPrevious:.0%} of previous step<extra></extra>",
        )
    )
    return fig.update_layout(margin=dict(l=110, r=10, t=10, b=10))


def campaign_bar(df: pd.DataFrame, metric: str, selected: list | None) -> go.Figure:
    if df.empty:
        return _empty()
    is_rate, is_money = metric.endswith("_rate"), metric in {
        "confirmed_value",
        "avg_deal",
    }
    d = df.sort_values(metric)
    text = [
        f"{v:.0%}" if is_rate else inr(v) if is_money else f"{v:.0f}" for v in d[metric]
    ]
    dim = [bool(selected) and c not in selected for c in d.campaign]
    fig = go.Figure(
        go.Bar(
            y=[CAMPAIGN_SHORT[c] for c in d.campaign],
            x=d[metric],
            orientation="h",
            customdata=d.campaign,
            text=text,
            textposition="outside",
            cliponaxis=False,
            marker=dict(
                color=[CAMPAIGN_COLORS[c] for c in d.campaign],
                opacity=[0.3 if x else 1 for x in dim],
                cornerradius=4,
            ),
            hovertemplate="<b>%{text}</b><br>%{customdata}<extra>click to filter</extra>",
        )
    )
    fig.update_xaxes(tickformat=".0%" if is_rate else None, showgrid=True)
    return fig.update_layout(margin=dict(l=80, r=50, t=10, b=10))


def donut(opps: pd.DataFrame, dim: str, value: str) -> go.Figure:
    if opps.empty:
        return _empty()
    if value == "count":
        g = opps.groupby(dim).size()
    else:
        g = opps.groupby(dim)[value].sum()
    g = g[g > 0]
    if g.empty:
        return _empty("Nothing to show for this measure")
    if dim == "stage":
        g = g.reindex([s for s in STAGE_ORDER if s in g.index])
    cmap = {
        "stage": STAGE_COLORS,
        "industry": INDUSTRY_COLORS,
        "originating_campaign_name": CAMPAIGN_COLORS,
    }.get(dim, {})
    colors = [cmap.get(k, ["#21764C", "#C77DBF"][i % 2]) for i, k in enumerate(g.index)]
    names = [CAMPAIGN_SHORT.get(k, label(k)) for k in g.index]
    total = g.sum()
    centre = inr(total) if value != "count" else f"{total:,}"
    fig = go.Figure(
        go.Pie(
            labels=names,
            values=g.values,
            customdata=list(g.index),
            hole=0.58,
            sort=False,
            marker=dict(colors=colors, line=dict(color="white", width=2)),
            textinfo="percent",
            textposition="inside",
            insidetextorientation="horizontal",
            hovertemplate="<b>%{label}</b><br>%{value:,.0f} · %{percent}<extra>click to filter</extra>",
        )
    )
    fig.add_annotation(
        text=f"<b>{centre}</b>", showarrow=False, font=dict(size=18, color=PLUM)
    )
    return fig.update_layout(
        legend=dict(orientation="v", x=1, y=0.5), margin=dict(l=0, r=0, t=0, b=0)
    )


def deal_histogram(opps: pd.DataFrame, bin_k: int, barmode: str) -> go.Figure:
    d = opps[opps.proposed_value_inr > 0].copy()
    if d.empty:
        return _empty()
    d["group"] = d.stage.map(
        lambda s: (
            "Confirmed"
            if s == "partner_confirmed"
            else "Lost / withdrawn" if s in {"lost", "withdrawn"} else "Open"
        )
    )
    colors = {"Confirmed": GREEN, "Open": "#8E6A8C", "Lost / withdrawn": "#A9A9A9"}
    lo = (d.proposed_value_inr.min() // (bin_k * 1000)) * bin_k * 1000
    fig = go.Figure()
    for g in ["Confirmed", "Open", "Lost / withdrawn"]:
        sub = d[d.group == g]
        if sub.empty:
            continue
        fig.add_histogram(
            x=sub.proposed_value_inr / 1000,
            name=g,
            marker=dict(color=colors[g], cornerradius=3),
            xbins=dict(start=lo / 1000, size=bin_k),
            opacity=0.85 if barmode == "overlay" else 1,
            hovertemplate=f"<b>%{{y}}</b> {g.lower()} deals<br>₹%{{x}}k bin<extra></extra>",
        )
    fig.add_vline(
        x=d.proposed_value_inr.median() / 1000,
        line=dict(color=MUTED, dash="dot", width=1),
        annotation_text=f"median {inr(d.proposed_value_inr.median())}",
        annotation_font=dict(size=11, color=MUTED),
    )
    fig.update_xaxes(title="Proposed deal value (₹ thousands)")
    fig.update_yaxes(title="Opportunities")
    return fig.update_layout(
        barmode=barmode,
        bargap=0.08,
        margin=dict(l=50, r=10, t=30, b=40),
        legend=dict(y=1.12, x=1, xanchor="right"),
    )


def activity_histogram(touches: pd.DataFrame, by: str) -> go.Figure:
    if touches.empty:
        return _empty()
    col = {"campaign": "campaign_name", "event": "event_type"}[by]
    fig = go.Figure()
    keys = (
        [c for c in CAMPAIGN_COLORS if c in set(touches[col])]
        if by == "campaign"
        else touches[col].value_counts().index.tolist()
    )
    event_ramp = [
        "#D8C6D8",
        "#B596B4",
        "#8E6A8C",
        "#6B4A6C",
        PLUM,
        GREEN,
        "#C3EDCB",
        "#D99A1E",
        "#A9A9A9",
    ]
    for i, k in enumerate(keys):
        sub = touches[touches[col] == k]
        fig.add_histogram(
            x=sub.occurred_at,
            name=CAMPAIGN_SHORT.get(k, label(k)),
            xbins=dict(size=7 * 864e5),
            marker=dict(color=CAMPAIGN_COLORS.get(k, event_ramp[i % len(event_ramp)])),
            hovertemplate="<b>%{y}</b> events · week of %{x|%d %b}<extra>%{fullData.name}</extra>",
        )
    fig.update_yaxes(title="Interactions / week")
    return fig.update_layout(
        barmode="stack",
        bargap=0.1,
        margin=dict(l=50, r=10, t=10, b=10),
        legend=dict(y=-0.2),
    )


RADAR_AXES = {
    "response_rate": "Response rate",
    "meeting_rate": "Meeting rate",
    "win_rate": "Win rate",
    "avg_deal": "Avg deal size",
    "confirmed_value": "Confirmed value",
    "reached": "Reach",
}


def radar(df: pd.DataFrame, selected: list) -> go.Figure:
    d = df[df.campaign.isin(selected)] if selected else df
    if d.empty:
        return _empty("Pick at least one campaign")
    # normalise each axis to the best campaign overall (0–100) so shapes compare
    norm = df[list(RADAR_AXES)].max().replace(0, 1)
    theta = list(RADAR_AXES.values()) + [list(RADAR_AXES.values())[0]]
    fig = go.Figure()
    for _, r in d.iterrows():
        vals = [100 * r[k] / norm[k] for k in RADAR_AXES]
        raw = [
            (
                f"{r[k]:.0%}"
                if k.endswith("_rate")
                else (
                    inr(r[k])
                    if k in {"avg_deal", "confirmed_value"}
                    else f"{r[k]:.0f} brands"
                )
            )
            for k in RADAR_AXES
        ]
        c = CAMPAIGN_COLORS[r.campaign]
        fig.add_scatterpolar(
            r=vals + vals[:1],
            theta=theta,
            name=CAMPAIGN_SHORT[r.campaign],
            customdata=raw + raw[:1],
            fill="toself",
            fillcolor=_alpha(c, 0.08),
            line=dict(color=c, width=2),
            marker=dict(size=8),
            hovertemplate="<b>%{customdata}</b><br>%{theta} · %{r:.0f}/100<extra>%{fullData.name}</extra>",
        )
    return fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(range=[0, 100], showticklabels=False, gridcolor="#E5E0E5"),
            angularaxis=dict(gridcolor="#E5E0E5", tickfont=dict(size=11)),
        ),
        margin=dict(l=40, r=40, t=20, b=20),
        legend=dict(y=-0.1),
    )


def trend(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for col, goal, c, name in [
        ("qualified", "qualified_goal", PLUM, "Qualified brands"),
        ("confirmed", "confirmed_goal", GREEN, "Confirmed partnerships"),
    ]:
        fig.add_scatter(
            x=df.date,
            y=df[col],
            name=name,
            mode="lines",
            line=dict(color=c, width=2, shape="hv"),
        )
        fig.add_scatter(
            x=df.date,
            y=df[goal],
            name=f"{name} goal",
            mode="lines",
            line=dict(color=c, width=1.5, dash="dash", shape="hv"),
            opacity=0.7,
        )
    fig.update_yaxes(title="Count", rangemode="tozero")
    return fig.update_layout(hovermode="x unified", margin=dict(l=50, r=10, t=10, b=10))


def _alpha(hex_color: str, a: float) -> str:
    h = hex_color.lstrip("#")
    return f"rgba({int(h[:2], 16)},{int(h[2:4], 16)},{int(h[4:], 16)},{a})"
