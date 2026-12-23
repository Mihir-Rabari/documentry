#!/usr/bin/env python3
"""Colour balance report: mean R, G, B, mean R-B (warm index), mean hue and the share of saturated pixels in the
yellow/orange/brass band (hue 20..70 deg, sat > 0.25). Usage: color_balance.py DIR_OR_FILES... (jpg, png, mp4).
Videos are sampled at ~6 frames. Prints a table and a summary line."""
import colorsys
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def frames(f):
    f = Path(f)
    if f.suffix.lower() in (".jpg", ".jpeg", ".png"):
        im = Image.open(f).convert("RGB")
        im.thumbnail((160, 160))
        return np.asarray(im, float).reshape(-1, 3)
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-t", "14", "-vf", "fps=6/14,scale=96:54",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(out, np.uint8).reshape(-1, 3).astype(float)


def stats(px):
    r, g, b = px.T / 255
    mx, mn = px.max(1) / 255, px.min(1) / 255
    d = mx - mn
    sat = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    dd = np.maximum(d, 1e-6)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    band = ((h >= 20) & (h <= 70) & (sat > .25) & (d > 0)).mean() * 100
    m = px.mean(0)
    # circular mean hue of coloured pixels
    c = sat > .1
    mh = (np.degrees(np.arctan2(np.sin(np.radians(h[c])).mean(), np.cos(np.radians(h[c])).mean())) % 360) if c.any() else float("nan")
    return m, m[0] - m[2], mh, band


def collect(args):
    files = []
    for a in args:
        p = Path(a)
        files += sorted(x for x in p.iterdir() if x.suffix.lower() in (".jpg", ".png", ".mp4") and x.stem != "grain") if p.is_dir() else [p]
    return files


def main(args):
    rows = []
    print("%-10s %6s %6s %6s %7s %7s %9s" % ("asset", "R", "G", "B", "R-B", "hue", "band%"))
    for f in collect(args):
        m, rb, h, band = stats(frames(f))
        rows.append((f.stem, rb, band))
        print("%-10s %6.1f %6.1f %6.1f %7.1f %7.0f %9.1f" % (f.stem, m[0], m[1], m[2], rb, h, band))
    rb = np.array([r[1] for r in rows])
    print("SUMMARY n=%d meanRB=%.1f minRB=%.1f maxRB=%.1f meanBand%%=%.1f maxBand%%=%.1f" % (
        len(rows), rb.mean(), rb.min(), rb.max(), np.mean([r[2] for r in rows]), max(r[2] for r in rows)))


if __name__ == "__main__":
    main(sys.argv[1:] or ["assets/media"])
