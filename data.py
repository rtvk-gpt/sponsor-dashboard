"""Load the RISA sponsor workbook and build point-in-time snapshots.

Rules from the workbook's 'Read me':
  * dedupe import retries on stable IDs
  * a selected date means end of that day (IST); nothing later leaks in
  * histories are full-state: take the latest version <= cutoff per entity
"""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import os

import pandas as pd

EVENT_YEAR = 2026
BUNDLED_DATA_PATH = Path(__file__).parent / "data" / "Sponsor_Dataset_1.xlsx"
DATA_PATH = Path(os.getenv("SPONSOR_XLSX", BUNDLED_DATA_PATH))

SHEETS = {  # sheet -> dedupe key
    "Event": None,
    "Targets": None,
    "Brands": "brand_id",
    "Sponsor campaigns": "sponsor_campaign_id",
    "Sponsor interactions": "interaction_id",
    "Brand qualification": "history_id",
    "Partner opportunities": "opportunity_id",
    "Opportunity history": "history_id",
}
ROOT_TOUCH = {"outreach_sent", "introduction_received", "web_inbound"}
OPEN_STAGES = {"prospecting", "contacted", "proposal_sent", "negotiating"}
PROPOSAL_PLUS = {"proposal_sent", "negotiating", "partner_confirmed"}


@lru_cache(maxsize=1)
def raw() -> dict[str, pd.DataFrame]:
    out = {}
    for sheet, key in SHEETS.items():
        df = pd.read_excel(DATA_PATH, sheet_name=sheet)
        out[sheet] = df.drop_duplicates(subset=key) if key else df

    source_event = out["Event"].iloc[0]
    if (
        DATA_PATH.resolve() == BUNDLED_DATA_PATH.resolve()
        and source_event.event_name == f"CampusFest {EVENT_YEAR - 1}"
    ):
        # Move the fictional timeline without altering the original workbook.
        source_year = source_event.event_starts_at.year
        offset = pd.DateOffset(years=EVENT_YEAR - source_year)
        for df in out.values():
            dates = df.select_dtypes(include="datetime").columns
            df[dates] = df[dates] + offset
        out["Event"]["event_name"] = f"CampusFest {EVENT_YEAR}"
    return out


def event() -> pd.Series:
    return raw()["Event"].iloc[0]


def campaigns() -> list[str]:
    return raw()["Sponsor campaigns"]["campaign_name"].tolist()


def latest(df: pd.DataFrame, key: str, cutoff: pd.Timestamp) -> pd.DataFrame:
    df = df[df["effective_at"] <= cutoff]
    return df.sort_values("effective_at").groupby(key, as_index=False).tail(1)


@dataclass
class Snapshot:
    cutoff: pd.Timestamp
    brands: pd.DataFrame  # filtered brand universe
    touches: pd.DataFrame  # interactions <= cutoff
    qual: pd.DataFrame  # latest qualification per brand
    opps: pd.DataFrame  # latest stage per opportunity (+ campaign, industry, support)
    target: pd.Series  # target version in force


def snapshot(as_of, campaigns_sel=None, industries=None, owners=None) -> Snapshot:
    r = raw()
    cutoff = pd.Timestamp(as_of).normalize() + pd.Timedelta(
        hours=23, minutes=59, seconds=59
    )

    brands = r["Brands"]
    if industries:
        brands = brands[brands["industry"].isin(industries)]
    if owners:
        brands = brands[brands["owner_name"].isin(owners)]
    ids = set(brands["brand_id"])

    def keep(df, camp_col):
        df = df[df["brand_id"].isin(ids)]
        return df[df[camp_col].isin(campaigns_sel)] if campaigns_sel else df

    touches = keep(r["Sponsor interactions"], "campaign_name")
    touches = touches[touches["occurred_at"] <= cutoff]

    qual = keep(
        latest(r["Brand qualification"], "brand_id", cutoff), "source_campaign_name"
    )

    meta = r["Partner opportunities"][
        ["opportunity_id", "originating_campaign_name", "support_type", "created_at"]
    ]
    opps = (
        latest(r["Opportunity history"], "opportunity_id", cutoff)
        .merge(meta, on="opportunity_id")
        .merge(r["Brands"][["brand_id", "industry"]], on="brand_id")
    )
    opps = keep(opps, "originating_campaign_name")

    t = r["Targets"]
    t = t[t["effective_at"] <= cutoff]
    target = (t if len(t) else r["Targets"]).sort_values("effective_at").iloc[-1]
    return Snapshot(cutoff, brands, touches, qual, opps, target)


# ---------- metrics ----------


def _brands(df, mask=None) -> set:
    return set((df[mask] if mask is not None else df)["brand_id"])


def funnel(s: Snapshot) -> pd.DataFrame:
    """Distinct brands at each step (populations differ; repeat outreach is not a new brand)."""
    t, o = s.touches, s.opps
    steps = [
        ("Reached", _brands(t, t.event_type.isin(ROOT_TOUCH))),
        (
            "Positive response",
            _brands(t, (t.outcome == "positive") | (t.event_type == "web_inbound")),
        ),
        ("Meeting held", _brands(t, t.event_type == "meeting_held")),
        ("Qualified", _brands(s.qual, s.qual.qualification_status == "qualified")),
        ("Proposal+", _brands(o, o.stage.isin(PROPOSAL_PLUS))),
        ("Confirmed", _brands(o, o.stage == "partner_confirmed")),
    ]
    df = pd.DataFrame(
        {"step": [n for n, _ in steps], "brands": [len(b) for _, b in steps]}
    )
    df["pct_prev"] = (df.brands / df.brands.shift(1)).fillna(1.0)
    return df


def kpis(s: Snapshot) -> dict:
    o = s.opps
    won = o[o.stage == "partner_confirmed"]
    return {
        "reached": len(_brands(s.touches, s.touches.event_type.isin(ROOT_TOUCH))),
        "meetings": len(_brands(s.touches, s.touches.event_type == "meeting_held")),
        "qualified": int((s.qual.qualification_status == "qualified").sum()),
        "qualified_goal": int(s.target.qualified_brands_goal),
        "confirmed": len(won),
        "confirmed_goal": int(s.target.confirmed_partnerships_goal),
        "confirmed_value": float(won.confirmed_value_inr.sum()),
        "cash_value": float(
            won.loc[won.support_type == "cash", "confirmed_value_inr"].sum()
        ),
        "pipeline_value": float(
            o.loc[o.stage.isin(OPEN_STAGES), "proposed_value_inr"].sum()
        ),
        "target_version": s.target.target_version,
    }


def campaign_table(s: Snapshot) -> pd.DataFrame:
    t, o, q = s.touches, s.opps, s.qual
    rows = []
    for c in campaigns():
        tc, oc = t[t.campaign_name == c], o[o.originating_campaign_name == c]
        reached = len(_brands(tc, tc.event_type.isin(ROOT_TOUCH)))
        positive = len(
            _brands(tc, (tc.outcome == "positive") | (tc.event_type == "web_inbound"))
        )
        meetings = len(_brands(tc, tc.event_type == "meeting_held"))
        qualified = int(
            (
                (q.source_campaign_name == c) & (q.qualification_status == "qualified")
            ).sum()
        )
        proposals = int(oc.stage.isin(PROPOSAL_PLUS | {"lost", "withdrawn"}).sum())
        won = oc[oc.stage == "partner_confirmed"]
        rows.append(
            dict(
                campaign=c,
                reached=reached,
                positive=positive,
                meetings=meetings,
                qualified=qualified,
                opportunities=len(oc),
                proposals=proposals,
                confirmed=len(won),
                confirmed_value=float(won.confirmed_value_inr.sum()),
                avg_deal=float(won.confirmed_value_inr.mean()) if len(won) else 0.0,
                response_rate=positive / reached if reached else 0.0,
                meeting_rate=meetings / reached if reached else 0.0,
                win_rate=len(won) / proposals if proposals else 0.0,
            )
        )
    return pd.DataFrame(rows)


def trend(as_of, campaigns_sel=None, industries=None, owners=None) -> pd.DataFrame:
    """Daily qualified / confirmed counts and goals, each day an honest snapshot."""
    start = pd.Timestamp(event().history_start)
    days = pd.date_range(start, pd.Timestamp(as_of).normalize(), freq="D")
    rows = []
    for d in days:
        s = snapshot(d, campaigns_sel, industries, owners)
        rows.append(
            dict(
                date=d,
                qualified=int((s.qual.qualification_status == "qualified").sum()),
                confirmed=int((s.opps.stage == "partner_confirmed").sum()),
                qualified_goal=int(s.target.qualified_brands_goal),
                confirmed_goal=int(s.target.confirmed_partnerships_goal),
            )
        )
    return pd.DataFrame(rows)
