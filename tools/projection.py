"""12-month traffic and income projection for doodypaws.com, in three scenarios.

These are estimates, not data. Writes data/board/projection.json as {rows, meta}.
Visits grow slowly at first (new sites get little Google traffic for months), modeled as
visits = visits_at_month_12 * (month / 12) ** 2.
Income = display ads (from month 4, after ad approval) + Amazon affiliate commissions
+ paid listings from local pooper scooper businesses (later months; needs outreach).
"""
import json
from pathlib import Path

START_YEAR, START_MONTH = 2026, 12  # month 1 = December 2026 (launch)
SCENARIOS = {
    #              visits at  pages per  ad RPM ($ per   ads start  click-out  buy rate  cart $  commission  listings start, added/mo, $/mo
    "Conservative": dict(v12=800,   ppv=1.2, rpm=3.0,  ads_from=4, ctr=0.02, conv=0.07, cart=35, rate=0.03, l_from=99, l_add=0, l_price=0),
    "Base":         dict(v12=4000,  ppv=1.3, rpm=6.0,  ads_from=4, ctr=0.03, conv=0.08, cart=40, rate=0.03, l_from=7,  l_add=1, l_price=15),
    "Optimistic":   dict(v12=15000, ppv=1.4, rpm=12.0, ads_from=4, ctr=0.04, conv=0.09, cart=45, rate=0.03, l_from=5,  l_add=2, l_price=20),
}


def month_label(i):
    m = START_MONTH - 1 + (i - 1)
    return f"{START_YEAR + m // 12}-{m % 12 + 1:02d}"


rows = []
for name, s in SCENARIOS.items():
    for i in range(1, 13):
        visits = round(s["v12"] * (i / 12) ** 2)
        pageviews = round(visits * s["ppv"])
        ads = pageviews / 1000 * s["rpm"] if i >= s["ads_from"] else 0.0
        affiliate = visits * s["ctr"] * s["conv"] * s["cart"] * s["rate"]
        listings_n = max(0, (i - s["l_from"] + 1) * s["l_add"]) if i >= s["l_from"] else 0
        listings = listings_n * s["l_price"]
        rows.append({
            "month": month_label(i), "month_number": i, "scenario": name,
            "visits": visits, "pageviews": pageviews,
            "ads": round(ads, 2), "affiliate": round(affiliate, 2),
            "paid_listings": listings_n, "listings": round(listings, 2),
            "total": round(ads + affiliate + listings, 2),
        })

code = Path(__file__).read_text(encoding="utf-8")
meta = [
    {"label": "projection.py", "value": code, "type": "code", "lang": "python"},
    {"label": "Status", "value": "Estimates made by Claude on 2026-11-29 before launch. Not real traffic or income."},
    {"label": "Costs not included", "value": "Domain renewal at GoDaddy (yearly). Hosting on GitHub Pages is free."},
]
out = Path(__file__).resolve().parent.parent / "data" / "board" / "projection.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"rows": rows, "meta": meta}, indent=1), encoding="utf-8")
for name in SCENARIOS:
    yr = sum(r["total"] for r in rows if r["scenario"] == name)
    m12 = next(r for r in rows if r["scenario"] == name and r["month_number"] == 12)
    print(f"{name:12s} month-12 visits {m12['visits']:>6}  month-12 income ${m12['total']:>7.2f}  year-1 total ${yr:>8.2f}")
