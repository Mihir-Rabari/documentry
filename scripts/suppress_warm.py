#!/usr/bin/env python3
"""Hue-selective desaturation of gold/yellow/olive/amber (hue 30..75 deg) in graded assets, in place.
Skin tones (hue < 28 deg) and all blues/greens/reds are left alone; the gold band is pulled to ~15% of its saturation.
usage: suppress_warm.py [--force] ID... (e.g. V12 P24). grade_media.sh calls it with --force on every freshly graded asset.
Without --force, IDs already listed in assets/media/.warm_done are skipped (guards against applying it twice by hand).
Videos are decoded and re-encoded with the same x264 settings as grade_media.sh."""
import subprocess
import sys
import numpy as np
from PIL import Image
from common import ROOT

MEDIA = ROOT / "assets" / "media"
DONE = MEDIA / ".warm_done"
STRENGTH = 0.85
WIDE = {"P20"}  # sunset skyline: orange (hue 12..30) has no skin in frame, so suppress it too


def weight(h, lo=26):
    # smooth window: 0 below 26 deg, 1 from 36 to 66 deg, 0 above 82 deg
    up = np.clip((h - lo) / 10, 0, 1)
    dn = np.clip((82 - h) / 16, 0, 1)
    return up * dn


def fix(rgb, lo=26):
    x = rgb.astype(np.float32) / 255
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    mx, mn = x.max(-1), x.min(-1)
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    h = np.where(h > 330, h - 360, h)  # reds just below 0 deg count as the low edge of the window
    w = weight(h, lo)[..., None] * STRENGTH
    y = (0.2126 * r + 0.7152 * g + 0.0722 * b)[..., None]
    out = x * (1 - w) + y * w
    # slight blue lean on what is left of the gold so it reads as cool neutral, not grey-yellow
    out[..., 2] += 0.012 * w[..., 0]
    out[..., 0] -= 0.008 * w[..., 0]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def photo(p, lo=26):
    im = Image.open(p).convert("RGB")
    Image.fromarray(fix(np.asarray(im), lo)).save(p, quality=95)


def video(p):
    tmp = p.with_suffix(".tmp.mp4")
    w, h, = 1920, 1080
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "30",
                            "-i", "-", "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-g", "6",
                            "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    n = w * h * 3
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n:
            break
        enc.stdin.write(fix(np.frombuffer(buf, np.uint8).reshape(h, w, 3)).tobytes())
    enc.stdin.close()
    enc.wait()
    dec.wait()
    tmp.replace(p)


def main(ids, force=False):
    done = set(DONE.read_text().split()) if DONE.exists() else set()
    for i in ids:
        if i in done and not force:
            print("skip", i)
            continue
        p = MEDIA / (i + (".mp4" if i.startswith("V") else ".jpg"))
        photo(p, -20) if i in WIDE else (video if i.startswith("V") else photo)(p)
        done.add(i)
        DONE.write_text("\n".join(sorted(done)))
        print("suppressed", i)


if __name__ == "__main__":
    args = sys.argv[1:]
    main([a for a in args if a != "--force"], "--force" in args)
