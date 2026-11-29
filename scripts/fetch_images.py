#!/usr/bin/env python3
"""Fetch real, licensed photographs for the documentary from Wikimedia Commons and NASA.

Every slot is a search query (or an exact Commons title) plus the storyboard shot(s) it serves.
The first search hit that passes the filters wins: bitmap JPEG/PNG/WebP, at least 1600 px wide,
an allowed licence (public domain, CC0, CC BY, CC BY-SA), no logo/map/diagram titles. Nothing
here is AI generated. Raw downloads go to assets/_raw/ (gitignored). Optimized 1920 to 2560 px
JPEGs go to assets/images/. assets/MANIFEST.json records file, source page, author, licence,
shot ids. script/CREDITS.md is generated from the manifest.

Usage: fetch_images.py [--refresh]
"""
import argparse
import html
import io
import json
import re
import time
import requests
from PIL import Image
from common import ROOT

IMG = ROOT / "assets" / "images"
RAW = ROOT / "assets" / "_raw" / "images"
MANIFEST = ROOT / "assets" / "MANIFEST.json"
CREDITS = ROOT / "script" / "CREDITS.md"
API = "https://commons.wikimedia.org/w/api.php"
S = requests.Session()
S.headers["User-Agent"] = "ai-documentary-asset-fetcher/1.0 (educational film project; contact via repo)"

OK_LIC = re.compile(r"^(public domain|pd|cc0|cc[ -]by(-sa)?[ -]\d|cc[ -]by(-sa)?$|attribution|no restrictions|usgov|u\.?s\.? government)", re.I)
BAD_TITLE = re.compile(r"logo|map|flag|diagram|icon|screenshot|chart|svg|coat of arms|poster|stamp|signature", re.I)

# (id, query, shots, purpose). Query may start with "File:" to request an exact title.
SLOTS = [
    # cold open, chapter 1: the line, the machine, the case files
    ("moth-bug", "File:H96566k.jpg", "S01-S08,S50", "The first computer bug, Harvard Mark II logbook, 1947"),
    ("network-cables", "File:NC patch cable yellow.jpg", "S12", "Network plumbing"),
    ("server-racks", "File:NOIRLab HQ Server Racks (6V6A0395-CC).jpg", "S18", "Racks"),
    ("circuit-board", "File:Macro circuit board.JPG", "S15", "Hardware macro"),
    ("punch-cards", "File:Punched card program deck.agr.jpg", "S05", "Archive of 1960s computing"),
    ("terminal-1970s", "File:DEC VT100 terminal.jpg", "S16", "Terminal"),
    ("padlock", "File:Padlock with chain.jpg", "S16", "Locks and security"),
    ("keyboard-mech", "File:Keychron K8 Non-Backlight Wireless Mechanical Keyboard (closeup).jpg", "S01", "Keyboard"),
    ("mozilla-office", "File:Mozilla Sign In Mozilla Taiwan Office (72739457).jpeg", "S17", "Software team"),
    # chapter 2: the year
    ("clock-pd", "File:Clock analog clock.jpg", "S25", "Public domain analog clock (analog clock)"),
    ("clock-cc0", "File:Round analog clock (Unsplash).jpg", "S25-S26", "CC0 clock alt"),
    ("stanford", "File:Hoover Tower Stanford January 2013.jpg", "S22", "Stanford"),
    ("math-blackboard", "File:Natalia Krizhanovskaya writes mathematical formulas on the blackboard 2021.jpg", "S26", "Mathematics"),
    ("crypto-blackboard", "File:Mathematics (cryptography) on a blackboard.jpg", "S26", "Mathematics 2"),
    ("deep-blue", "File:IBM rs6000 SP - Deep Blue.jpg", "S21", "Earlier AI milestone, 1997"),
    ("abacus", "File:20th Century Small Wooden Abacus.jpg", "S27", "Counting before computers"),
    ("ibm-pc", "File:IBM Personal Computer (1981).jpg", "S27", "Personal computer adoption comparison"),
    # chapter 3: the machines
    ("die-alpha", "File:DEC Alpha 21066-AA CPU die shot - 24685183237.jpg", "S31-S33", "Die shot, public domain"),
    ("die-alpha-2", "File:DEC Alpha 21066-AA CPU die shot - 27776406079.jpg", "S33", "Die shot 2, public domain"),
    ("gpu-core", "File:NVIDIA G80 GPU Core.jpg", "S31", "GPU die, public domain"),
    ("gpu-workstation", "File:NVIDIA GPU workstation.webp", "S35", "GPU workstation, CC0"),
    ("wafer", "File:Silicon wafer researcher.jpg", "S32", "Wafer"),
    ("cleanroom", "File:Semiconductor clean room.jpg", "S32", "Cleanroom"),
    ("tsmc-fab14", "File:TSMC Fab 14B May 2025 1.jpg", "S34", "TSMC Fab 14B, Tainan"),
    ("tsmc-fab18", "File:TSMC Fab 18 May 2025.jpg", "S34", "TSMC Fab 18"),
    ("tsmc-trucks", "File:Trucks entering and leaving TSMC Fab 18 May 2025.jpg", "S34", "Fab logistics"),
    ("agc", "File:Apollo Guidance Computer.jpg", "S21", "Apollo Guidance Computer"),
    ("hamilton", "File:Margaret Hamilton - restoration.jpg", "S21", "Software engineering pioneer, public domain"),
    ("hsinchu", "Hsinchu", "S34", "Taiwan street"),
    # valley 1: the power
    ("substation", "File:Substation in Vääksy at night.jpg", "S40", "Substation at night"),
    ("switchyard", "File:Switchyard of electric substation 750kV.png", "S40", "Switchyard"),
    ("pylons-sunset", "File:Electricity pylons, sunset 02.jpg", "S40", "Pylons at dusk"),
    ("cooling-towers", "File:Cooling towers of a nuclear power plant.jpg", "S41", "Cooling towers"),
    ("nyc-night", "File:Manhattan at night north of Rockefeller Center (11226).jpg", "S41", "NYC for scale"),
    ("datacenter-roof", "File:Data center roof.jpg", "S41", "Data center roof cooling, CC0"),
    # chapter 4: the work
    ("reading-room", "reading room library", "S52", "Library"),
    ("card-catalog", "File:Inside a card catalog at the Indiana State Library - ask the librarian.jpg", "S52", "Verification by humans"),
    ("loom-cards", "File:A Jacquard loom showing information punchcards, National Museum of Scotland.jpg", "S50", "Work and machines"),
    ("pylons-2", "File:Electricity pylons, sunset 01.jpg", "S40", "Pylons"),
    ("ipad-bw", "File:Pure-mathematics-formulæ-blackboard.jpg", "S26", "Math formulas, public domain"),
    # chapter 5: the rules
    ("ep-strasbourg", "European Parliament Strasbourg", "S60", "EU"),
    ("berlaymont", "Berlaymont", "S60", "EU Commission"),
    ("books-stack", "books spines", "S64", "Books"),
    ("printing-press", "printing press", "S64", "Copyright origin"),
    ("courthouse", "courthouse", "S63", "Courts"),
    # chapter 6: the escape
    # valley 2
    ]

# Extra NASA sources by search term (images-api.nasa.gov, public domain by policy).
NASA = [
    ("nasa-earth-night", "city lights night earth", "S42"),
]


def getjson(params):
    for i in range(8):
        r = S.get(API, params=params)
        try:
            return r.json()
        except ValueError:
            time.sleep(6 * (i + 1))
    return {}


def commons(slot_q, n=25):
    time.sleep(1.2)
    if slot_q.startswith("File:"):
        r = getjson(dict(action="query", titles=slot_q, prop="imageinfo", iiprop="url|size|mime|extmetadata",
                                   iiurlwidth=2560, format="json"))
    else:
        r = getjson(dict(action="query", generator="search", gsrsearch=slot_q + " filetype:bitmap",
                                   gsrnamespace=6, gsrlimit=n, prop="imageinfo", iiprop="url|size|mime|extmetadata",
                                   iiurlwidth=2560, format="json"))
    pages = sorted((r.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0))
    return [p for p in pages if p.get("imageinfo")]


def meta_of(p):
    ii = p["imageinfo"][0]
    m = ii["extmetadata"]
    clean = lambda k: html.unescape(re.sub(r"<[^>]+>", "", m.get(k, {}).get("value", ""))).strip()
    return dict(title=p["title"], page=ii["descriptionurl"], url=ii.get("thumburl") or ii["url"],
                orig=ii["url"], width=ii["width"], height=ii["height"], mime=ii["mime"],
                author=clean("Artist") or "Unknown", license=clean("LicenseShortName"),
                license_url=clean("LicenseUrl"), credit=clean("Credit"))


def acceptable(md, exact):
    if md["mime"] not in ("image/jpeg", "image/png", "image/webp"):
        return False
    if md["width"] < 1600:
        return False
    if not OK_LIC.search(md["license"] or ""):
        return False
    if not exact and BAD_TITLE.search(md["title"]):
        return False
    return True


def FALLBACK(url):
    from urllib.parse import urlparse
    name = urlparse(url).path.split("/")[-1]
    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{name}?width=2560"


def download(url, dest_raw):
    if dest_raw.exists() and dest_raw.stat().st_size > 10000:
        return
    for i in range(6):
        r = S.get(url if i < 4 else FALLBACK(url), timeout=120)
        time.sleep(0.5)
        if r.status_code == 429 or r.status_code >= 500:
            wait = min(int(r.headers.get("retry-after", 5 * (i + 1))), 660)
            print(f"   rate limited, waiting {wait}s", flush=True)
            time.sleep(wait + 2)
            continue
        r.raise_for_status()
        dest_raw.write_bytes(r.content)
        return
    raise RuntimeError(f"download failed {url}")


def optimize(raw, dest):
    im = Image.open(raw).convert("RGB")
    w, h = im.size
    if w > 2560:
        im = im.resize((2560, round(h * 2560 / w)), Image.LANCZOS)
    im.save(dest, "JPEG", quality=86, optimize=True, progressive=True)
    return im.size


def nasa(term):
    r = S.get("https://images-api.nasa.gov/search", params=dict(q=term, media_type="image"), timeout=60).json()
    for it in r["collection"]["items"][:12]:
        d = it["data"][0]
        links = S.get(f"https://images-api.nasa.gov/asset/{d['nasa_id']}", timeout=60).json()["collection"]["items"]
        big = [l["href"] for l in links if re.search(r"~(large|medium|orig)\.jpg$", l["href"])]
        if big:
            return dict(title=d["title"], page=f"https://images.nasa.gov/details/{d['nasa_id']}", url=sorted(big)[0],
                        orig=big[0], width=0, height=0, mime="image/jpeg",
                        author=d.get("photographer") or d.get("secondary_creator") or d.get("center", "NASA"),
                        license="Public domain (NASA)", license_url="https://www.nasa.gov/nasa-brand-center/images-and-media/",
                        credit="NASA")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="re-download even if the file exists")
    a = ap.parse_args()
    IMG.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {"images": [], "audio": [], "code": []}
    have = {e["id"]: e for e in manifest["images"]}
    used_titles = {e["source_title"] for e in manifest["images"]}
    n = 0
    for sid, q, shots, purpose in SLOTS:
        n += 1
        fname = f"{n:02d}-{sid}.jpg"
        if sid in have and (IMG / have[sid]["file"].split("/")[-1]).exists() and not a.refresh:
            continue
        exact = q.startswith("File:")
        chosen = None
        for p in commons(q):
            md = meta_of(p)
            if md["title"] in used_titles:
                continue
            if acceptable(md, exact):
                chosen = md
                break
        if not chosen:
            print(f"!! no acceptable result for {sid}: {q}")
            continue
        time.sleep(1.0)
        raw = RAW / (fname.replace(".jpg", "") + ".src")
        try:
            download(chosen["url"], raw)
        except Exception as e:
            print(f"!! download failed for {sid}: {e}")
            continue
        size = optimize(raw, IMG / fname)
        used_titles.add(chosen["title"])
        have[sid] = dict(id=sid, file=f"assets/images/{fname}", source_title=chosen["title"], source_url=chosen["page"],
                         download_url=chosen["orig"], author=chosen["author"], license=chosen["license"],
                         license_url=chosen["license_url"], width=size[0], height=size[1], shots=shots,
                         purpose=purpose, source="Wikimedia Commons", fair_use=False)
        print(f"ok {fname}: {chosen['title']} | {chosen['license']} | {chosen['author'][:30]}", flush=True)
        manifest["images"] = sorted(have.values(), key=lambda e: e["file"])
        MANIFEST.write_text(json.dumps(manifest, indent=2))
    for sid, term, shots in NASA:
        fname = f"{len(SLOTS) + 1 + [x[0] for x in NASA].index(sid):02d}-{sid}.jpg"
        if sid in have and not a.refresh:
            continue
        md = nasa(term)
        if not md:
            print(f"!! nasa nothing for {term}")
            continue
        raw = RAW / (fname.replace(".jpg", "") + ".src")
        download(md["url"], raw)
        size = optimize(raw, IMG / fname)
        have[sid] = dict(id=sid, file=f"assets/images/{fname}", source_title=md["title"], source_url=md["page"],
                         download_url=md["url"], author=md["author"], license=md["license"], license_url=md["license_url"],
                         width=size[0], height=size[1], shots=shots, purpose=term, source="NASA Image and Video Library",
                         fair_use=False)
        print(f"ok {fname}: {md['title']} | NASA")
    fetch_code(manifest)
    keep = {e["file"].split("/")[-1] for e in have.values()}
    for f in IMG.glob("*"):
        if f.name not in keep:
            f.unlink()
    manifest["images"] = sorted(have.values(), key=lambda e: e["file"])
    MANIFEST.write_text(json.dumps(manifest, indent=2))
    write_credits(manifest)
    print(f"{len(manifest['images'])} images in manifest")


CODE = [
    ("openbsd_tcp_input.c.txt", "OpenBSD", "BSD",
     "https://raw.githubusercontent.com/openbsd/src/master/sys/netinet/tcp_input.c",
     "https://github.com/openbsd/src/blob/master/sys/netinet/tcp_input.c", r"sack", "S01-S08"),
    ("ffmpeg_h264_slice.c.txt", "FFmpeg", "LGPL-2.1+",
     "https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/h264_slice.c",
     "https://github.com/FFmpeg/FFmpeg/blob/master/libavcodec/h264_slice.c", r"slice_table", "S15"),
    ("freebsd_svc_rpcsec_gss.c.txt", "FreeBSD", "BSD",
     "https://raw.githubusercontent.com/freebsd/freebsd-src/main/sys/rpc/rpcsec_gss/svc_rpcsec_gss.c",
     "https://github.com/freebsd/freebsd-src/blob/main/sys/rpc/rpcsec_gss/svc_rpcsec_gss.c", r"svc_rpc_gss_validate", "S16"),
]


def fetch_code(manifest):
    d = ROOT / "assets" / "code"
    d.mkdir(parents=True, exist_ok=True)
    out = []
    for fn, proj, lic, raw, page, pat, shots in CODE:
        try:
            lines = S.get(raw, timeout=60).text.splitlines()
        except Exception as e:
            print("!! code fetch failed", fn, e)
            continue
        hit = next((i for i, l in enumerate(lines) if re.search(pat, l)), 0)
        a = max(hit - 12, 0)
        body = lines[a:a + 90]
        hdr = f"/* Excerpt of {page.split('/blob/')[1]} from {proj} ({lic}), lines {a + 1}-{a + len(body)} as fetched {time.strftime('%Y-%m-%d')}. Source: {page} */"
        (d / fn).write_text(hdr + "\n" + "\n".join(body) + "\n")
        out.append(dict(file=f"assets/code/{fn}", project=proj, license=lic, source_url=page, first_line=a + 1, shots=shots))
        print("code", fn, a + 1)
    manifest["code"] = out


def used_images():
    """Image files actually referenced by index.html and compositions/*.html."""
    import re
    txt = "".join(f.read_text() for f in [ROOT / "index.html", *sorted((ROOT / "compositions").glob("*.html"))])
    return set(re.findall(r"assets/images/[^\"')\s]+", txt))


def update_youtube_images(img_lines):
    """Keep the image credits in script/YOUTUBE.md identical to the images used in the film."""
    import re
    yt = ROOT / "script" / "YOUTUBE.md"
    s = yt.read_text()
    new = "## Image credits (also shown as small source lines on screen)\n\n" + "\n".join(img_lines) + "\n\n"
    s = re.sub(r"## Image credits.*?(?=## Source code excerpts)", lambda m: new, s, flags=re.S)
    yt.write_text(s)


def write_credits(manifest):
    lines = ["# Credits", "",
             "Generated by `scripts/fetch_images.py` and `scripts/make_sfx.py` from `assets/MANIFEST.json`. Reuse in the end card and the YouTube description.",
             "", "## Images", ""]
    used = used_images()
    img_lines = [f"- {e['source_title'].replace('File:', '')}: {e['author']}, {e['license']}. {e['source_url']}"
                 for e in manifest["images"] if e["file"] in used]
    lines += img_lines
    update_youtube_images(img_lines)
    if manifest.get("code"):
        lines += ["", "## Source code excerpts", ""]
        for c in manifest["code"]:
            lines.append(f"- {c['file']}: {c['project']} ({c['license']}). {c['source_url']}")
    if manifest.get("audio"):
        lines += ["", "## Audio", ""]
        for c in manifest["audio"]:
            lines.append(f"- {c['file']}: {c['title']}, {c['author']}, {c['license']}. {c['source_url']}")
    lines += ["", "## Data", "",
              "Numbers come from the sources listed in `script/SOURCES.md` (Epoch AI data under CC BY, Stanford AI Index, company publications).", ""]
    CREDITS.write_text("\n".join(lines))


if __name__ == "__main__":
    main()
