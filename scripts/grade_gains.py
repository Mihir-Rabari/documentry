#!/usr/bin/env python3
"""Per-asset cast removal for scripts/grade_media.sh. Samples ~6 frames per proxy video (the image for photos),
computes gray-world gains and removes 90% of the cast toward a very slightly cool target (R-B about -4), gains clamped 0.5..2.0.
Widened from 75% and 0.8..1.25 because strongly warm sources (P15, P02, V17) stayed warm with the tighter limits. Writes script/grade_gains.json."""
import json
import os
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
REF = Path(os.environ.get("AIDOC_REF", ROOT.parent / "_ref"))
STRENGTH, LO, HI = 0.90, 0.50, 2.00
TARGET = np.array([-2.0, -4.4, 2.0])  # target offsets (levels) from the gray mean; G is held 4.4 low because
# the grade adds about +4.4 of green relative to R and B (measured), which would otherwise tint clips green


def gains(px):
    px = px.reshape(-1, 3)
    m = px.mean(0)
    # dark assets get a more neutral target because the lifted blue blacks of the grade cool them further
    dark = float(np.clip(1 - m.mean() / 90, 0, 1)) * 8
    off = TARGET + np.array([dark / 2, 0, -dark / 2])
    want = m.mean() + off
    # gray-world gains, refined 4 times against the clipped result so saturated highlights do not defeat the correction
    g = np.ones(3)
    for _ in range(4):
        cur = np.minimum(px * g, 255).mean(0)
        g = np.clip(g * (want / np.maximum(cur, 1)) ** STRENGTH, LO, HI)
    return [round(float(x), 4) for x in g], [round(float(x), 1) for x in m]


def video_px(f):
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-t", "14", "-vf", "fps=6/14,scale=64:36",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(out, np.uint8).reshape(-1, 3).astype(float)


res = {}
for f in sorted((REF / "media/proxy").glob("V*.mp4")):
    res[f.stem] = gains(video_px(f))
for f in sorted((REF / "media/photo").glob("P*.jpg")):
    im = Image.open(f).convert("RGB")
    im.thumbnail((256, 256))
    res[f.stem] = gains(np.asarray(im, float))
out = {k: {"gains": g, "mean_rgb": m} for k, (g, m) in res.items()}
(ROOT / "script/grade_gains.json").write_text(json.dumps(out, indent=1) + "\n")
print("wrote %d entries" % len(out))
