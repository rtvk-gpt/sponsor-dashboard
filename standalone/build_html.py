"""Bundle the cleaned workbook + plotly.js + template into ONE offline HTML file.

python standalone/build_html.py            -> sponsor_dashboard.html
"""

import json
import os
import sys
from pathlib import Path

import plotly

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
import data  # noqa: E402

iso = lambda s: s.dt.strftime("%Y-%m-%dT%H:%M:%S")


def payload() -> dict:
    r = data.raw()
    ev, b = r["Event"].iloc[0], r["Brands"]
    i, q = r["Sponsor interactions"], r["Brand qualification"]
    meta = r["Partner opportunities"][
        ["opportunity_id", "originating_campaign_name", "support_type", "created_at"]
    ].assign(created_at=lambda d: iso(d.created_at))
    o = (
        r["Opportunity history"]
        .merge(meta, on="opportunity_id")
        .merge(b[["brand_id", "industry"]], on="brand_id")
    )
    t = r["Targets"]
    rec = (
        lambda df, cols: df.assign(**{"t": iso(df[cols.pop("t")])})
        .rename(columns=cols)[list(cols.values()) + ["t"]]
        .to_dict("records")
    )
    return {
        "event": {
            "name": ev.event_name,
            "start": f"{ev.history_start:%Y-%m-%d}",
            "end": f"{ev.history_end:%Y-%m-%d}",
            "opens": f"{ev.event_starts_at:%Y-%m-%d}",
        },
        "campaigns": data.campaigns(),
        "brands": b.rename(
            columns={
                "brand_id": "b",
                "brand_name": "n",
                "industry": "i",
                "owner_name": "w",
            }
        )[["b", "n", "i", "w"]].to_dict("records"),
        "campaign_meta": r["Sponsor campaigns"]
        .rename(columns={"campaign_name": "c", "owner_name": "w", "channel": "ch"})[
            ["c", "w", "ch"]
        ]
        .to_dict("records"),
        "inter": rec(
            i,
            {
                "brand_id": "b",
                "brand_name": "n",
                "campaign_name": "c",
                "event_type": "e",
                "outcome": "o",
                "t": "occurred_at",
            },
        ),
        "qual": rec(
            q,
            {
                "brand_id": "b",
                "qualification_status": "s",
                "source_campaign_name": "c",
                "t": "effective_at",
            },
        ),
        "opp": rec(
            o,
            {
                "opportunity_id": "o",
                "brand_id": "b",
                "brand_name": "n",
                "stage": "s",
                "proposed_value_inr": "p",
                "confirmed_value_inr": "v",
                "owner_name": "w",
                "originating_campaign_name": "c",
                "support_type": "u",
                "industry": "i",
                "created_at": "k",
                "t": "effective_at",
            },
        ),
        "targets": rec(
            t,
            {
                "qualified_brands_goal": "q",
                "confirmed_partnerships_goal": "g",
                "target_version": "n",
                "t": "effective_at",
            },
        ),
    }


def main(out="sponsor_dashboard.html"):
    js = Path(
        os.path.dirname(plotly.__file__), "package_data", "plotly.min.js"
    ).read_text()
    html = (ROOT / "template.html").read_text()
    html = html.replace("/*__PLOTLY__*/", js.replace("</script", "<\\/script"))
    html = html.replace(
        "/*__DATA__*/ null",
        json.dumps(payload(), separators=(",", ":")).replace("</", "<\\/"),
    )
    Path(out).write_text(html, encoding="utf-8")
    print(f"wrote {out} ({Path(out).stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main(*sys.argv[1:])
