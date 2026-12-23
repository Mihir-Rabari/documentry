#!/usr/bin/env python3
"""Find, download and proxy licensed b-roll and photos. Nothing here is committed except this script.

Stages (run in order):
  search    query Wikimedia Commons, NASA, Internet Archive, Mixkit -> _ref/media/candidates.json
  thumbs    download small previews of every candidate -> _ref/media/thumbs/ (for contact sheets)
  download  fetch the curated picks in script/media_picks.json, write script/media_manifest.json
  proxy     transcode videos to 1920x1080 30fps H.264 (all-intra-ish, GOP 1) in _ref/media/proxy/

Sources allowed: Wikimedia Commons (PD, CC0, CC BY, CC BY-SA), NASA / US government works,
Internet Archive public-domain items, Mixkit (Stock Video Free License). Pexels and Pixabay block
scripted access (HTTP 403), so they are not used.
"""
import argparse
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.parse

import requests

from common import REF, ROOT, run

MEDIA = REF / "media"
UA = {"User-Agent": "RemyReelBot/1.0 (documentary reel research; https://github.com/heygen-com/hyperframes)"}
COMMONS = "https://commons.wikimedia.org/w/api.php"
PICKS = ROOT / "script" / "media_picks.json"
MANIFEST = ROOT / "script" / "media_manifest.json"

OK_LICENSE = re.compile(r"^(public domain|pd\b|cc0|cc[ -]by(?!.*(nc|nd))|cc[ -]by[ -]sa|attribution)", re.I)
BAD_LICENSE = re.compile(r"(\bnc\b|-nc|\bnd\b|-nd|non-?commercial|no ?deriv|all rights|fair use|unknown)", re.I)
BAD_AUTHOR = re.compile(r"(getty|associated press|\bap\b|reuters|bloomberg|afp|shutterstock|alamy|corbis|press)", re.I)

# beat -> (source, query, kind)
QUERIES = {
    "hook_price": [("commons", "dollar banknotes money", "bitmap"), ("commons", "one hundred dollar bills", "bitmap"), ("mixkit", "money", "video")],
    "origin_app": [("commons", "iPhone 4 hand", "bitmap"), ("commons", "iPhone 4 app screen", "bitmap"), ("mixkit", "smartphone", "video")],
    "founders": [("commons", "Kevin Systrom", "bitmap"), ("commons", "Mike Krieger Instagram", "bitmap"), ("commons", "Mark Zuckerberg", "bitmap")],
    "sf_office": [("commons", "San Francisco skyline", "bitmap"), ("commons", "San Francisco South of Market", "bitmap"), ("commons", "San Francisco", "video"), ("mixkit", "san francisco", "video")],
    "startup_work": [("commons", "startup office laptops", "bitmap"), ("mixkit", "coding", "video"), ("mixkit", "typing laptop", "video"), ("mixkit", "office", "video")],
    "photo_sharing": [("commons", "taking a photo with a smartphone", "bitmap"), ("commons", "people taking photos with phones", "bitmap"), ("mixkit", "taking photo", "video"), ("mixkit", "social media", "video")],
    "growth_users": [("commons", "crowd smartphones", "bitmap"), ("mixkit", "crowd", "video"), ("mixkit", "people using phones", "video")],
    "facebook_hq": [("commons", "Facebook headquarters Menlo Park", "bitmap"), ("commons", "Facebook campus", "bitmap"), ("commons", "Facebook sign Menlo Park", "bitmap")],
    "deal_money": [("commons", "stock exchange trading floor", "bitmap"), ("commons", "stock market", "bitmap"), ("mixkit", "stock market", "video"), ("mixkit", "business", "video")],
    "docs_filing": [("commons", "contract signing", "bitmap"), ("mixkit", "documents", "video"), ("commons", "SEC headquarters", "bitmap")],
    "ipo_2012": [("commons", "Facebook IPO Nasdaq 2012", "bitmap"), ("commons", "Nasdaq MarketSite Times Square", "bitmap"), ("commons", "Facebook IPO", "video")],
    "whatsapp": [("commons", "WhatsApp", "bitmap"), ("commons", "WhatsApp Brian Acton", "bitmap"), ("mixkit", "messaging", "video")],
    "billion_users": [("commons", "Instagram app smartphone", "bitmap"), ("mixkit", "scrolling phone", "video"), ("nasa", "earth at night city lights", "video")],
    "tech_2012": [("commons", "smartphone 2012", "bitmap"), ("commons", "Silicon Valley", "bitmap"), ("ia", "computer technology", "movies")],
}


def get_json(url, params=None, tries=10):
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=60)
        except requests.RequestException as e:
            print("net error", e, file=sys.stderr)
            time.sleep(5)
            continue
        if r.status_code == 200:
            j = r.json()
            if isinstance(j, dict) and j.get("error", {}).get("code", "").startswith(("cirrussearch-too-busy", "ratelimited")):
                time.sleep(20)
                continue
            time.sleep(1.5)
            return j
        wait = int(r.headers.get("Retry-After", "20")) if r.status_code == 429 else 5
        print(f"HTTP {r.status_code}, wait {wait}s", file=sys.stderr)
        time.sleep(max(wait, 10))
    raise RuntimeError("giving up on " + url)


def strip(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or ""))).strip()


def commons_info(titles, width=0):
    """imageinfo for exact titles (list of 'File:...')."""
    out = {}
    for i in range(0, len(titles), 20):
        j = get_json(COMMONS, dict(action="query", format="json", titles="|".join(titles[i:i + 20]),
                                   prop="imageinfo", iiprop="url|size|mime|extmetadata|mediatype|timestamp",
                                   iiurlwidth=width or 640))
        for p in j.get("query", {}).get("pages", {}).values():
            if "imageinfo" in p:
                out[p["title"]] = p
    return out


def commons_record(p):
    ii = p["imageinfo"][0]
    m = ii.get("extmetadata", {})
    g = lambda k: strip(m.get(k, {}).get("value", ""))
    return dict(source="commons", title=p["title"], page=ii["descriptionurl"], url=ii["url"], thumb=ii.get("thumburl"),
                width=ii["width"], height=ii["height"], mime=ii["mime"], duration=ii.get("duration"),
                author=g("Artist"), license=g("LicenseShortName"), license_url=g("LicenseUrl") or None,
                date=g("DateTimeOriginal") or g("DateTime"), credit=g("Credit"), usage=g("UsageTerms"))


def license_ok(rec):
    lic = rec.get("license", "")
    if not lic or BAD_LICENSE.search(lic) or not OK_LICENSE.search(lic):
        return False
    if BAD_AUTHOR.search(rec.get("author", "") + " " + rec.get("credit", "")):
        return False
    return True


def search_commons(q, kind):
    j = get_json(COMMONS, dict(action="query", format="json", generator="search", gsrsearch=f"{q} filetype:{kind}",
                               gsrnamespace=6, gsrlimit=25, prop="imageinfo",
                               iiprop="url|size|mime|extmetadata|timestamp", iiurlwidth=640))
    return [commons_record(p) for p in j.get("query", {}).get("pages", {}).values() if "imageinfo" in p]


def search_nasa(q, kind):
    j = get_json("https://images-api.nasa.gov/search", dict(q=q, media_type=kind))
    out = []
    for it in j["collection"]["items"][:12]:
        d = it["data"][0]
        out.append(dict(source="nasa", title=d["nasa_id"], page=f"https://images.nasa.gov/details/{d['nasa_id']}",
                        asset_api=it["href"], thumb=(it.get("links") or [{}])[0].get("href"), width=0, height=0,
                        author=d.get("photographer") or d.get("secondary_creator") or d.get("center", "NASA"),
                        license="Public domain (NASA)", license_url="https://www.nasa.gov/nasa-brand-center/images-and-media/",
                        date=d.get("date_created", ""), desc=d.get("title", "")))
    return out


def search_ia(q, kind):
    j = get_json("https://archive.org/advancedsearch.php",
                 dict(q=f'({q}) AND mediatype:{kind} AND (licenseurl:*publicdomain* OR collection:prelinger)',
                      fl=["identifier", "title", "licenseurl", "creator", "year"], rows=15, output="json"))
    out = []
    for d in j["response"]["docs"]:
        out.append(dict(source="ia", title=d["identifier"], page=f"https://archive.org/details/{d['identifier']}",
                        thumb=f"https://archive.org/services/img/{d['identifier']}", width=0, height=0,
                        author=str(d.get("creator", "unknown")), license="Public domain",
                        license_url=d.get("licenseurl") or "https://archive.org/details/prelinger", date=str(d.get("year", "")),
                        desc=d.get("title", "")))
    return out


def search_mixkit(q, kind):
    slug = urllib.parse.quote(q.replace(" ", "-"))
    for base in (f"https://mixkit.co/free-stock-video/{slug}/", f"https://mixkit.co/free-stock-video/discover/{slug}/"):
        r = requests.get(base, headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
        time.sleep(1)
        if r.status_code == 200:
            break
    else:
        return []
    out, seen = [], set()
    for m in re.finditer(r'href="(/free-stock-video/([a-z0-9-]+-(\d+))/)"', r.text):
        if m.group(3) in seen:
            continue
        seen.add(m.group(3))
        n = m.group(3)
        out.append(dict(source="mixkit", title=m.group(2), page="https://mixkit.co" + m.group(1), mixkit_id=n,
                        url=f"https://assets.mixkit.co/videos/{n}/{n}-1080.mp4",
                        thumb=f"https://assets.mixkit.co/videos/{n}/{n}-thumb-720-0.jpg", width=1920, height=1080,
                        author="Mixkit contributor", license="Mixkit Stock Video Free License",
                        license_url="https://mixkit.co/license/#videoFree", date=""))
    return out[:14]


SEARCH = dict(commons=search_commons, nasa=search_nasa, ia=search_ia, mixkit=search_mixkit)


def stage_search():
    MEDIA.mkdir(parents=True, exist_ok=True)
    cands, seen = [], set()
    for beat, qs in QUERIES.items():
        for src, q, kind in qs:
            try:
                res = SEARCH[src](q, kind)
            except Exception as e:  # keep going, report
                print("search failed", src, q, e, file=sys.stderr)
                continue
            keep = 0
            for r in res:
                key = (r["source"], r["title"])
                if key in seen:
                    continue
                if r["source"] == "commons" and not license_ok(r):
                    continue
                seen.add(key)
                r.update(beat=beat, query=q, kind="video" if kind in ("video", "movies") else "photo")
                cands.append(r)
                keep += 1
            print(f"{beat:14} {src:8} {q!r:45} {len(res):3} found {keep:3} kept")
    (MEDIA / "candidates.json").write_text(json.dumps(cands, indent=1))
    print(len(cands), "candidates")


def stage_thumbs():
    cands = json.loads((MEDIA / "candidates.json").read_text())
    d = MEDIA / "thumbs"
    d.mkdir(exist_ok=True)
    for i, c in enumerate(cands):
        c["thumb_file"] = f"{i:03d}.jpg"
        out = d / c["thumb_file"]
        if out.exists() or not c.get("thumb"):
            continue
        for _ in range(4):
            r = requests.get(c["thumb"], headers=UA, timeout=60)
            if r.status_code == 200:
                out.write_bytes(r.content)
                break
            time.sleep(10)
        time.sleep(0.6)
    (MEDIA / "candidates.json").write_text(json.dumps(cands, indent=1))


def download_file(url, dest):
    if dest.exists() and dest.stat().st_size > 10000:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(8):
        r = requests.get(url, headers=UA, timeout=300, stream=True)
        if r.status_code == 200:
            with open(dest, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
            time.sleep(1.5)
            return
        time.sleep(max(int(r.headers.get("Retry-After", "20")), 15))
    raise RuntimeError("download failed " + url)


def ext_of(url, default):
    m = re.search(r"\.(jpe?g|png|webm|ogv|mp4)(?:$|\?)", url, re.I)
    return "." + m.group(1).lower() if m else default


def attribution(rec):
    lic = rec["license"]
    if rec["source"] == "mixkit":
        return f"Video: \"{rec['title_human']}\", Mixkit ({lic})"
    if rec["source"] == "commons":
        a = rec["author"] or "unknown author"
        return f"{rec['title_human']} by {a}, {lic}, via Wikimedia Commons"
    return f"{rec['title_human']}, {rec['author']}, {lic}"


def human(title):
    t = re.sub(r"^File:", "", title)
    t = re.sub(r"\.(jpe?g|png|webm|ogv)$", "", t, flags=re.I)
    return re.sub(r"-\d+$", "", t).replace("-", " ") if "-" in t and " " not in t else t


def stage_download():
    picks = json.loads(PICKS.read_text())
    today = dt.date.today().isoformat()
    commons_titles = [p["key"] for p in picks if p["source"] == "commons"]
    info = {}
    for kind_width, kind in ((2560, "photo"), (0, "video")):
        ts = [p["key"] for p in picks if p["source"] == "commons" and p["kind"] == kind]
        info.update(commons_info(ts, kind_width or 640))
    manifest = []
    for p in picks:
        rec = dict(id=p["id"], kind=p["kind"], source=p["source"], beat=p["beat"])
        sub = "video" if p["kind"] == "video" else "photo"
        if p["source"] == "commons":
            r = commons_record(info[p["key"]])
            assert license_ok(r), ("license rejected", p["key"], r["license"])
            if p["kind"] == "photo":
                url = r["thumb"] if r["width"] > 2560 else r["url"]
                modification = "downscaled by Wikimedia thumbnailer to 2560 px wide" if url != r["url"] else "none"
            else:
                url, modification = r["url"], "none (transcoded to H.264 proxy for rendering, scaled and cropped to 16:9)"
            dest = MEDIA / sub / (p["id"] + ext_of(url, ".jpg"))
            rec.update(title=r["title"], title_human=human(r["title"]), source_url=url, page_url=r["page"], author=r["author"],
                       license=r["license"], license_url=r["license_url"], original_size=[r["width"], r["height"]],
                       date_created=r["date"], modification=modification)
        elif p["source"] == "mixkit":
            n = re.search(r"-(\d+)$", p["key"]).group(1)
            pg = requests.get(f"https://mixkit.co/free-stock-video/{p['key']}/", headers={"User-Agent": "Mozilla/5.0"}, timeout=60).text
            sizes = sorted({int(x) for x in re.findall(rf"assets\.mixkit\.co/videos/{n}/{n}-(\d+)\.mp4", pg)})
            assert sizes, ("no mp4 on page", p["key"])
            best = max(sizes)
            url = f"https://assets.mixkit.co/videos/{n}/{n}-{best}.mp4"
            time.sleep(1)
            dest = MEDIA / "video" / (p["id"] + ".mp4")
            rec.update(title=p["key"], title_human=p["key"].rsplit("-", 1)[0].replace("-", " ").capitalize(), source_url=url,
                       page_url=f"https://mixkit.co/free-stock-video/{p['key']}/", author="Mixkit contributor (credited on Mixkit only as Mixkit)",
                       license="Mixkit Stock Video Free License", license_url="https://mixkit.co/license/#videoFree",
                       original_size=[best * 16 // 9, best], date_created="", modification="transcoded to H.264 proxy, scaled and cropped to 16:9")
        else:
            raise SystemExit("unsupported source " + p["source"])
        download_file(url, dest)
        rec["local_path"] = str(dest.relative_to(REF))
        rec["date_checked"] = today
        rec["attribution"] = attribution(rec)
        manifest.append(rec)
        print("ok", p["id"], rec["title"][:60])
    MANIFEST.write_text(json.dumps(dict(generated=today, assets=manifest), indent=1, ensure_ascii=False))


def stage_proxy():
    d = MEDIA / "proxy"
    d.mkdir(exist_ok=True)
    m = json.loads(MANIFEST.read_text())
    for a in m["assets"]:
        if a["kind"] != "video":
            continue
        out = d / (a["id"] + ".mp4")
        if not out.exists():
            run(["ffmpeg", "-y", "-i", str(REF / a["local_path"]), "-t", "20", "-an",
                 "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1",
                 "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-g", "1", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)])
        a["proxy_path"] = str(out.relative_to(REF))
        pr = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,duration",
                  "-of", "json", str(out)])
        s = json.loads(pr.stdout)["streams"][0]
        a["proxy"] = dict(width=s["width"], height=s["height"], fps=s["r_frame_rate"], duration_s=round(float(s["duration"]), 2))
        print(a["id"], a["proxy"])
    MANIFEST.write_text(json.dumps(m, indent=1, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["search", "thumbs", "download", "proxy"])
    a = ap.parse_args()
    dict(search=stage_search, thumbs=stage_thumbs, download=stage_download, proxy=stage_proxy)[a.stage]()


if __name__ == "__main__":
    main()
