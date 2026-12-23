#!/usr/bin/env python3
"""Per-shot caption contrast. For every shot, sample the graded source frame (clip at its trim point or photo, with the
shot's own dim overlay, Ken Burns ignored) under the caption band (y 940..1020), take the 98th-percentile luminance as the
worst case, put the 80% ink scrim over it and compute WCAG contrast of caption paper and accent keyword against it.
Also tests mid-frame graphic text (y 280..640, large text, 3:1) over the dimmed media for shots with a dim overlay.
Writes analysis/caption_contrast_shots.txt; exit 1 if any sample is below 4.5:1.
Run after scripts/grade_media.sh and scripts/shots.py."""
import json
import subprocess
import sys
import numpy as np
from io import BytesIO
from PIL import Image
from common import ROOT
from palette import INK, CAPTION as PAPER, ACCENT, SCRIM_ALPHA, rgb
CAP_ALPHA = SCRIM_ALPHA * 0.92   # the bottom gradient is at about 92% of its peak at the top edge of the caption (y 956)

M = ROOT / "assets/media"
DIM = {"stat": .55, "date": .58, "doc": .66, "quote": .62, "split": .62, "swap": .62, "endplate": .8}


def lin(c):
    c = c / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def lum(c):
    c = np.asarray(c, float)
    return float((lin(c) * [.2126, .7152, .0722]).sum()) if c.ndim == 1 else (lin(c) * [.2126, .7152, .0722]).sum(-1)


def frame(s):
    a = s["args"]
    mid = a.get("clip") or a.get("img") or a.get("bg") or ("P22" if s["recipe"] == "endplate" else None)
    if mid is None:
        return np.zeros((1080, 1920, 3))
    if mid.startswith("V"):
        t = float(a.get("ss", 0)) + s["dur"] / 2
        out = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "%.2f" % t, "-i", str(M / (mid + ".mp4")), "-frames:v", "1", "-vf", "scale=1920:1080", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        im = Image.open(BytesIO(out)).convert("RGB")
    else:
        im = Image.open(M / (mid + ".jpg")).convert("RGB").resize((1920, 1080))
    return np.asarray(im, float)


def ratio(fg, bg_l):
    a, b = lum(fg), bg_l
    return (max(a, b) + .05) / (min(a, b) + .05)


rows, fail, worst, worst_mid = [], 0, 99, 99
for s in json.loads((ROOT / "script/shots.json").read_text())["shots"]:
    f = frame(s)
    d = DIM.get(s["recipe"], 0)
    if s["recipe"] == "linecard":
        rows.append("%s linecard (flat card, no scrim needed)" % s["id"]); continue
    f = f * (1 - d) + np.array(rgb(INK)) * d
    band = lum(f[940:1020])
    p = np.percentile(band, 98)
    # luminance of the composited pixel: scrim over the sampled pixel, in linear light
    scr = np.array(rgb(INK), float)
    px = np.percentile(f[940:1020].reshape(-1, 3), 98, axis=0)
    comp = px * (1 - CAP_ALPHA) + scr * CAP_ALPHA
    bl = lum(comp)
    rp, rb = ratio(rgb(PAPER), bl), ratio(rgb(ACCENT), bl)
    ok = min(rp, rb) >= 4.5
    fail += not ok
    worst = min(worst, rp, rb)
    extra = ""
    if d:  # graphic text (kicker, number, quote) sits mid-frame over the dimmed media, with no scrim: test it too
        pm = np.percentile(f[280:640].reshape(-1, 3), 98, axis=0)
        rm = ratio(rgb(PAPER), lum(pm))
        okm = rm >= 3.0  # large display text (WCAG 1.4.3 large-text threshold)
        fail += not okm
        worst_mid = min(worst_mid, rm)
        extra = " mid-text paper %5.2f %s" % (rm, "OK" if okm else "FAIL")
    rows.append("%s %-8s paper %5.2f accent %5.2f %s%s" % (s["id"], s["recipe"], rp, rb, "OK" if ok else "FAIL", extra))
rows.append("worst mid-frame text %.2f:1 (large-text threshold 3.0)" % worst_mid)
rows.append("worst %.2f:1  %s" % (worst, "PASS" if not fail else "%d FAIL" % fail))
(ROOT / "analysis/caption_contrast_shots.txt").write_text("\n".join(rows) + "\n")
print("\n".join(rows[-6:]))
sys.exit(1 if fail else 0)
