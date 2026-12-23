#!/usr/bin/env python3
"""Side-by-side QA images: new film frame (left) vs matching reference frame (right), labelled, plus cut cadence strips.
Reads the rendered film (default renders/raw.mp4 or renders/remy-reel-v4.mp4) and the reference videos in _ref/refs (style study only).
Writes renders/qa/compare/*.jpg (git-ignored).
usage: python3 scripts/compare_refs.py [film.mp4]"""
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from common import ROOT

REFS = ROOT.parent / "_ref/refs"
AN4 = ROOT.parent / "_ref/an4"
FF = str(ROOT.parent / "_ref/bin/ffmpeg")
OUT = ROOT / "renders/qa/compare"
OUT.mkdir(parents=True, exist_ok=True)
film = Path(sys.argv[1]) if len(sys.argv) > 1 else next(p for p in (ROOT / "renders/remy-reel-v4.mp4", ROOT / "renders/raw.mp4") if p.exists())
PW, PH = 960, 540
try:
    FONT = ImageFont.truetype(str(next((ROOT / "assets/fonts").rglob("Poppins-Medium.ttf"))), 22)
except StopIteration:
    FONT = ImageFont.load_default()


def grab(path, t):
    p = subprocess.run([FF, "-v", "error", "-ss", "%.4f" % t, "-i", str(path), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    from io import BytesIO
    im = Image.open(BytesIO(p.stdout)).convert("RGB")
    return im.resize((PW, PH), Image.LANCZOS)


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 30], fill=(0, 0, 0))
    d.text((8, 3), text, fill=(255, 255, 0), font=FONT)
    return im


def pair(name, t_new, ref, t_ref, note=""):
    a = label(grab(film, t_new), "NEW  %.2fs  %s" % (t_new, note))
    b = label(grab(REFS / (ref + ".mp4"), t_ref), "REF  %s  %.2fs" % (ref, t_ref))
    im = Image.new("RGB", (PW * 2, PH))
    im.paste(a, (0, 0))
    im.paste(b, (PW, 0))
    im.save(OUT / (name + ".jpg"), quality=90)


def strip(name, t_new, ref, t_ref, n=6, dt=1 / 30):
    """n consecutive frames, new on the top row and reference below."""
    w, h = 640, 360
    im = Image.new("RGB", (w * n // 2, h * 4))
    for r, (src, t0, tag) in enumerate(((film, t_new, "NEW"), (REFS / (ref + ".mp4"), t_ref, "REF " + ref))):
        for k in range(n):
            f = grab(src, t0 + k * dt).resize((w, h))
            label_im = ImageDraw.Draw(f)
            label_im.text((6, 4), "%s %.3f" % (tag, t0 + k * dt), fill=(255, 255, 0), font=FONT)
            im.paste(f, ((k % (n // 2)) * w, r * 2 * h + (k // (n // 2)) * h))
    im.save(OUT / (name + ".jpg"), quality=88)


def cadence():
    sj = json.loads((ROOT / "script/shots.json").read_text())
    new_cuts = [s["t0"] for s in sj["shots"][1:]]
    rows = [("NEW film", new_cuts, sj["film"])]
    for i in ("DeppenJMfjv", "DdR32Wpy4mg", "Dgm3V8hxY3I", "Dgks-ZTIi4_"):
        c = json.loads((AN4 / i / "cuts.json").read_text())
        rows.append((i + " (first 30 s)", c["cut_times"], min(c["dur"], 30)))
    W, rh = 1900, 70
    im = Image.new("RGB", (W + 20, rh * len(rows) + 10), (12, 16, 22))
    d = ImageDraw.Draw(im)
    span = 30.0
    for r, (nm, cuts, dur) in enumerate(rows):
        y = 5 + r * rh
        d.text((10, y), "%s: %d cuts in %.0f s" % (nm, sum(c <= span for c in cuts), min(span, dur)), fill=(255, 255, 255), font=FONT)
        for c in cuts:
            if c <= span:
                x = 10 + int(c / span * W)
                d.line([x, y + 30, x, y + 62], fill=(92, 182, 255), width=1)
    im.save(OUT / "cadence_strips.jpg", quality=90)


if __name__ == "__main__":
    pair("01_caption_a", 8.0, "DeppenJMfjv", 9.45, "narration caption")
    pair("01_caption_b", 12.0, "Df94xUysQpS", 33.7, "narration caption")
    pair("02_hero_keyword", 30.1, "Dgm3V8hxY3I", 22.3, "hero keyword S032")
    pair("02_hero_keyword_b", 51.9, "Dgm3V8hxY3I", 22.3, "hero keyword S055")
    pair("03_title_stack", 20.9, "DgU51NNIBcL", 24.2, "hero number S022")
    pair("04_line_card", 14.3, "DgpS8RdAczS", 21.3, "line card S015")
    pair("04_line_card_b", 75.5, "DgpS8RdAczS", 21.3, "line card S078")
    pair("05_counter", 2.0, "DeppenJMfjv", 2.5, "glow counter S002")
    pair("06_typewriter", 48.2, "DdR32Wpy4mg", 14.0, "typewriter S052")
    pair("07_lower_third", 12.4, "Det5j7eum6i", 24.0, "lower third S013")
    pair("08_annotation", 36.6, "DgpS8RdAczS", 40.6, "circle S037")
    pair("08_annotation_b", 57.4, "DgpS8RdAczS", 40.6, "marker S061")
    pair("09_numerals", 34.4, "DhDtnooTyWW", 15.1, "oblique numerals S035")
    pair("09_endplate", 90.0, "Dgks-ZTIi4_", 70.0, "end plate S091")
    sj = json.loads((ROOT / "script/shots.json").read_text())
    wh = next(s for i, s in enumerate(sj["shots"]) if s["tr"] == "whip" and sj["shots"][i - 1]["dur"] > 0.6)
    strip("10_transition_whip", wh["t0"] - 3 / 30, "DeppenJMfjv", 3.40)
    cadence()
    print("wrote", OUT)
