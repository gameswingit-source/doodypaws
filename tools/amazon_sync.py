"""Pull live product photos, prices and deals from Amazon's Creators API into data/amazon.json.

Amazon only allows product images, prices and deal info on the site when they come from its API,
so this is the only way that data should get onto the site. build.py reads data/amazon.json and
shows a price only if it was fetched recently; a script on each page also hides any price older
than 24 hours, so a stalled sync never leaves stale prices up.

Needs two environment variables, from Associates Central > Tools > Creators API:
    AMAZON_CREATORS_CLIENT_ID
    AMAZON_CREATORS_CLIENT_SECRET
The partner tag comes from config.json ("amazon_tag"). Products are looked up by the "asin"
field in data/links.*.json.

Usage:  python tools/amazon_sync.py          (exits quietly if the keys aren't set)
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKEN_URL = "https://api.amazon.com/auth/o2/token"  # NA region (credential version 3.1)
GET_ITEMS_URL = "https://creatorsapi.amazon/catalog/v1/getItems"
MARKETPLACE = "www.amazon.com"
RESOURCES = [
    "itemInfo.title",
    "images.primary.medium",
    "images.primary.large",
    "offersV2.listings.price",
    "offersV2.listings.dealDetails",
    "offersV2.listings.availability",
    "offersV2.listings.isBuyBoxWinner",
    "offersV2.listings.type",
]


def post_json(url, body, headers, tries=5):
    data = json.dumps(body).encode()
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, method="POST",
                                     headers={"Content-Type": "application/json", **headers})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < tries - 1:
                time.sleep(2 ** attempt)
                continue
            raise SystemExit(f"{url}: HTTP {e.code} {e.read().decode(errors='replace')[:500]}")
    raise SystemExit(f"{url}: too many retries")


def get_token(cid, secret):
    r = post_json(TOKEN_URL, {"grant_type": "client_credentials", "client_id": cid,
                              "client_secret": secret, "scope": "creatorsapi::default"}, {})
    return r["access_token"]


def pick(d, *path):
    for p in path:
        if not isinstance(d, dict):
            return None
        d = d.get(p)
    return d


def parse_item(it, fetched):
    listings = pick(it, "offersV2", "listings") or []
    best = next((l for l in listings if l.get("isBuyBoxWinner")), listings[0] if listings else {})
    price = best.get("price") or {}
    deal = best.get("dealDetails") or {}
    img = pick(it, "images", "primary", "large") or pick(it, "images", "primary", "medium") or {}
    avail = pick(best, "availability", "type")
    rec = {
        "title": pick(it, "itemInfo", "title", "displayValue"),
        "url": it.get("detailPageURL"),
        "image": img.get("url"),
        "fetched": fetched,
        "available": avail not in ("OUT_OF_STOCK", "UNAVAILABLE"),
    }
    if not best.get("violatesMAP") and pick(price, "money", "displayAmount"):
        rec["price"] = pick(price, "money", "displayAmount")
        if pick(price, "savings", "percentage"):
            rec["savings_pct"] = int(pick(price, "savings", "percentage"))
            rec["was"] = pick(price, "savingBasis", "money", "displayAmount")
    if deal:
        rec["deal"] = deal.get("badge") or "Deal"
        if deal.get("endTime"):
            rec["deal_ends"] = deal["endTime"]
    return rec


def main():
    cid, secret = os.environ.get("AMAZON_CREATORS_CLIENT_ID"), os.environ.get("AMAZON_CREATORS_CLIENT_SECRET")
    if not (cid and secret):
        print("amazon_sync: no Creators API keys set, skipping")
        return
    tag = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))["amazon_tag"]
    asins = set()
    for f in (ROOT / "data").glob("links.*.json"):
        for v in json.loads(f.read_text(encoding="utf-8")).values():
            if v.get("asin"):
                asins.add(v["asin"])
    asins = sorted(asins)
    token = get_token(cid, secret)
    headers = {"Authorization": f"Bearer {token}", "x-marketplace": MARKETPLACE}
    fetched = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out, errors = {}, []
    for i in range(0, len(asins), 10):
        batch = asins[i:i + 10]
        r = post_json(GET_ITEMS_URL, {"itemIds": batch, "itemIdType": "ASIN", "partnerTag": tag,
                                      "marketplace": MARKETPLACE, "languagesOfPreference": ["en_US"],
                                      "resources": RESOURCES}, headers)
        items = pick(r, "itemsResult", "items") or pick(r, "itemResults", "items") or []
        for it in items:
            if it.get("asin"):
                out[it["asin"]] = parse_item(it, fetched)
        errors += [f'{e.get("code")}: {e.get("message")}' for e in r.get("errors") or []]
        time.sleep(1.1)  # stay under 1 request per second
    (ROOT / "data" / "amazon.json").write_text(json.dumps({"fetched": fetched, "items": out}, indent=1),
                                               encoding="utf-8")
    print(f"amazon_sync: {len(out)} of {len(asins)} products updated")
    for e in errors:
        print("  ", e)
    if asins and not out:
        sys.exit(1)


if __name__ == "__main__":
    main()
