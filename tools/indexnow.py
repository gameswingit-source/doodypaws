#!/usr/bin/env python3
"""Tell Bing (and other IndexNow engines) about new or changed pages.

Usage:
  python tools/indexnow.py            # submit every URL in docs/sitemap.xml
  python tools/indexnow.py URL [URL]  # submit just these URLs
Run after the new build is live on doodypaws.com. The key file is written by build.py.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
key = CFG["indexnow_key"]
host = CFG["domain"]
urls = sys.argv[1:] or re.findall(r"<loc>([^<]+)</loc>", (ROOT / "docs" / "sitemap.xml").read_text(encoding="utf-8"))
body = json.dumps({"host": host, "key": key, "keyLocation": f"https://{host}/{key}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req, timeout=30) as r:
    print(f"IndexNow: HTTP {r.status} for {len(urls)} URLs")
