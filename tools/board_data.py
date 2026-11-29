"""Write the board's content list from the last build: data/board/content.csv.

Run after build.py. traffic.csv, income.csv and setup.csv in data/board/ are kept by hand
(by the weekly upkeep run) and only get their header row here if they don't exist yet.
data/board/ is git-ignored: earnings and traffic stay out of the public repo.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOARD = ROOT / "data" / "board"
BOARD.mkdir(parents=True, exist_ok=True)
cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
stats = json.loads((ROOT / "data" / "build-stats.json").read_text(encoding="utf-8"))

with open(BOARD / "content.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["slug", "title", "category", "published", "updated", "words", "affiliate_links", "url"])
    for g in sorted(stats["guides"], key=lambda g: (g["date"], g["title"]), reverse=True):
        w.writerow([g["slug"], g["title"], g["category"], g["date"], g["updated"], g["words"],
                    g["affiliate_links"], f"{cfg['base_url'].rstrip('/')}/guides/{g['slug']}/"])

HEADERS = {
    "traffic.csv": ["week_start", "visitors", "pageviews", "search_clicks", "search_impressions", "affiliate_clicks"],
    "income.csv": ["month", "source", "amount", "status"],
}
for name, header in HEADERS.items():
    p = BOARD / name
    if not p.exists():
        with open(p, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(header)
print(f"content.csv: {len(stats['guides'])} guides")
