#!/usr/bin/env python3
"""Verify the licensed-media manifest. Exit 0 only if every asset passes.

Checks per asset: file exists; license is allowed (no NC/ND/unknown); author is not a news agency;
the license page is re-fetched and must show the license (file page on Commons, license text on Mixkit);
proxy clips are 1920x1080 30fps. Global: >=10 videos, >=25 photos, no media binaries tracked by git.
Use --update to write the fresh license_page_check result into script/media_manifest.json.
Use --offline to skip network fetches (file, license-name and proxy checks only).
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time

import urllib.error
import urllib.request

from common import REF, ROOT

MANIFEST = ROOT / "script" / "media_manifest.json"
UA = {"User-Agent": "RemyReelBot/1.0 (license verification; https://github.com/heygen-com/hyperframes)"}
BAD_LICENSE = re.compile(r"(\bnc\b|-nc|\bnd\b|-nd|non-?commercial|no ?deriv|all rights|fair use|unknown)", re.I)
OK_LICENSE = re.compile(r"^(public domain|cc0|cc[ -]by|mixkit stock video free license)", re.I)
BAD_AUTHOR = re.compile(r"(getty|associated press|\bap\b|reuters|bloomberg|afp|shutterstock|alamy|corbis)", re.I)
MEDIA_EXT = (".mp4", ".mov", ".webm", ".ogv", ".jpg", ".jpeg", ".png", ".webp", ".wav", ".mp3")


def page_text(url):
    ua = UA if "wikimedia" in url else {"User-Agent": "Mozilla/5.0"}
    code = 0
    for _ in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=60) as r:
                body = r.read().decode("utf-8", "replace")
            time.sleep(1.5)
            return body
        except urllib.error.HTTPError as e:
            code = e.code
            time.sleep(max(int(e.headers.get("Retry-After", "20") or 20), 15))
    raise RuntimeError(f"HTTP {code} for {url}")


def check_license_page(a):
    html = page_text(a["page_url"])
    low = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).lower()
    if a["source"] == "mixkit":
        if 'data-license="videorestricted"' in html.lower() or "mixkit restricted license" in low:
            return False, "page says Mixkit Restricted License (personal use only)"
        if 'data-license="videofree"' not in html.lower() or "mixkit stock video free license" not in low:
            return False, "page does not state the Mixkit Stock Video Free License"
        lic = page_text("https://mixkit.co/license/").lower()
        if "videofree" not in lic or "free" not in lic:
            return False, "license page missing"
        return True, "file page states the Mixkit Stock Video Free License (no restricted notice); https://mixkit.co/license/ lists videoFree (free for commercial use, no attribution)"
    if a["license_url"]:
        key = re.sub(r"^https?://", "", a["license_url"]).rstrip("/").lower()
        if key not in html.lower().replace("https://", "").replace("http://", ""):
            # Commons shows the PD status in its "Licensing" section without always linking the PDM URL.
            # Accept that documented statement, but only for items whose manifest license is Public Domain.
            if re.match(r"public domain", a["license"], re.I) and re.search(
                    r"(licensing|permission) (\[ ?edit ?\] |\( ?reusing this file ?\) )?public domain", low):
                return True, f"file page Licensing/Permission section states 'Public domain' (PD template; {a['license_url']} not linked)"
            return False, "license URL not linked from file page"
        return True, f"file page links {a['license_url']} and shows '{a['license']}'"
    if "public domain" in low or "cc0" in low or "no known copyright" in low:
        return True, f"file page states '{a['license']}' (public domain text found)"
    return False, "no license text found on page"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    data = json.loads(MANIFEST.read_text())
    errs = []
    n_v = n_p = 0
    for a in data["assets"]:
        i = a["id"]
        n_v += a["kind"] == "video"
        n_p += a["kind"] == "photo"
        f = REF / a["local_path"]
        if not f.exists() or f.stat().st_size < 10000:
            errs.append(f"{i}: file missing {f}")
        if not a.get("license") or BAD_LICENSE.search(a["license"]) or not OK_LICENSE.search(a["license"]):
            errs.append(f"{i}: license not allowed: {a.get('license')!r}")
        if BAD_AUTHOR.search(a.get("author", "")):
            errs.append(f"{i}: press/agency author {a['author']!r}")
        for k in ("source_url", "page_url", "author", "license", "attribution", "date_checked"):
            if not a.get(k):
                errs.append(f"{i}: missing {k}")
        if a["kind"] == "video":
            p = a.get("proxy", {})
            if (p.get("width"), p.get("height"), p.get("fps")) != (1920, 1080, "30/1") or not p.get("duration_s"):
                errs.append(f"{i}: proxy not 1920x1080 30fps: {p}")
            if not (REF / a.get("proxy_path", "none")).exists():
                errs.append(f"{i}: proxy file missing")
        if not args.offline:
            try:
                ok, why = check_license_page(a)
            except Exception as e:
                ok, why = False, f"fetch failed: {e}"
            a["license_page_check"] = dict(ok=ok, detail=why, checked=dt.date.today().isoformat())
            a["date_checked"] = dt.date.today().isoformat()
            print(("OK  " if ok else "FAIL"), i, why[:90])
            if not ok:
                errs.append(f"{i}: license page check: {why}")
        elif not a.get("license_page_check", {}).get("ok"):
            errs.append(f"{i}: no recorded passing license_page_check")
    if n_v < 10:
        errs.append(f"only {n_v} videos (need 10)")
    if n_p < 25:
        errs.append(f"only {n_p} photos (need 25)")
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    bad = [t for t in tracked if t.lower().endswith(MEDIA_EXT) and not t.startswith("analysis/design/")]
    if bad:
        errs.append(f"media binaries tracked by git: {bad[:5]}")
    if args.update and not args.offline:
        MANIFEST.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    print(f"{n_v} videos, {n_p} photos, {len(errs)} problems")
    for e in errs:
        print(" -", e)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
