"""Colours and Plotly template, taken from the Bengaluru Sponsorship Deck."""

import plotly.graph_objects as go
import plotly.io as pio

# Deck chrome
PLUM, PLUM_DARK = "#4F3550", "#3B273C"
GREEN, MINT, MINT_BG = "#21764C", "#C3EDCB", "#EDF8EA"
INK, MUTED, GRID = "#222222", "#6B6B6B", "#ECE9EC"

# Campaign identity (deck route colours, nudged to pass CVD / chroma checks).
# Fixed by entity, never by rank, so filtering never repaints a campaign.
CAMPAIGN_COLORS = {
    "Creator Network Referrals": "#21864F",  # creator  -> green
    "Warm Partner Introductions": "#82408A",  # alumni   -> plum
    "Partner Interest Form": "#C77DBF",  # inbound  -> mauve
    "Past Conversation Revival": "#D99A1E",  # revival  -> amber
    "Brand Discovery Email": "#D9534F",  # cold     -> red
    "Brand Leader LinkedIn": "#3A7FB8",  # linkedin -> blue
}
CAMPAIGN_SHORT = {
    "Creator Network Referrals": "Creator",
    "Warm Partner Introductions": "Warm intro",
    "Partner Interest Form": "Inbound",
    "Past Conversation Revival": "Revival",
    "Brand Discovery Email": "Cold email",
    "Brand Leader LinkedIn": "LinkedIn",
}

# Opportunity stage: ordinal plum ramp for open stages, green for won, greys for closed.
STAGE_ORDER = [
    "prospecting",
    "contacted",
    "proposal_sent",
    "negotiating",
    "partner_confirmed",
    "lost",
    "withdrawn",
]
STAGE_COLORS = {
    "prospecting": "#D8C6D8",
    "contacted": "#B596B4",
    "proposal_sent": "#8E6A8C",
    "negotiating": "#4F3550",
    "partner_confirmed": GREEN,
    "lost": "#A9A9A9",
    "withdrawn": "#D3D3D3",
}
INDUSTRY_COLORS = {  # reuse the validated categorical order
    "Food and beverage": "#21864F",
    "Mobility": "#82408A",
    "Consumer products": "#C77DBF",
    "Media": "#D99A1E",
    "Education": "#3A7FB8",
    "Personal care": "#D9534F",
}


def label(s: str) -> str:
    return s.replace("_", " ").capitalize()


def inr(v: float) -> str:
    """Indian short form: ₹12.8L, ₹1.2Cr, ₹95k."""
    if v >= 1e7:
        return f"₹{v / 1e7:.2f}Cr"
    if v >= 1e5:
        return f"₹{v / 1e5:.1f}L"
    if v >= 1e3:
        return f"₹{v / 1e3:.0f}k"
    return f"₹{v:,.0f}"


pio.templates["deck"] = go.layout.Template(
    layout=dict(
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=12, color=INK),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=list(CAMPAIGN_COLORS.values()),
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(gridcolor=GRID, zeroline=False, linecolor=GRID, tickcolor=GRID),
        yaxis=dict(gridcolor=GRID, zeroline=False, linecolor=GRID, tickcolor=GRID),
        hoverlabel=dict(bgcolor="white", bordercolor=PLUM, font=dict(color=INK)),
        legend=dict(orientation="h", y=-0.15, x=0, font=dict(size=11)),
        bargap=0.25,
    )
)
pio.templates.default = "plotly+deck"
