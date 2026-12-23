#!/usr/bin/env python3
"""Reference study helper: contact sheets, palette and grade stats, cut counts.
Usage: python3 scripts/ref_study.py   (reads $AIDOC_REF/an2/<id>/f_*.jpg made by ffmpeg fps=1)"""
import colorsys, glob, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
from common import REF
AN = REF / "an2"
IDS = sorted(p.name for p in AN.iterdir() if p.is_dir())
out = {}
for i in IDS:
    fr = sorted(glob.glob(str(AN / i / "f_*.jpg")))
    n = len(fr)
    k = min(24, n); pick = [fr[int(j * n / k)] for j in range(k)]
    W, H = 320, 180
    sheet = Image.new("RGB", (W * 6, H * ((k + 5) // 6)))
    for j, p in enumerate(pick):
        im = Image.open(p).convert("RGB").resize((W, H)); d = ImageDraw.Draw(im)
        t = os.path.basename(p)[2:5]; d.text((4, 4), f"{int(t)-1}s", fill=(255, 255, 0))
        sheet.paste(im, ((j % 6) * W, (j // 6) * H))
    sheet.save(AN / f"{i}_sheet.jpg", quality=80)
    a = np.concatenate([np.asarray(Image.open(p).convert("RGB").resize((96, 54))).reshape(-1, 3) for p in fr]).astype(float) / 255
    luma = a @ [0.2126, 0.7152, 0.0722]
    hsv = np.array([colorsys.rgb_to_hsv(*x) for x in a[::7]])
    q = (a * 255 // 32).astype(int)
    keys, cnt = np.unique(q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2], return_counts=True)
    top = [f"#{((k_>>6)*32+16):02x}{(((k_>>3)&7)*32+16):02x}{((k_&7)*32+16):02x}" for k_ in keys[np.argsort(-cnt)[:5]]]
    mean = a.mean(0) * 255
    out[i] = dict(frames=n, p5=round(float(np.percentile(luma, 5)), 3), p50=round(float(np.median(luma)), 3), p95=round(float(np.percentile(luma, 95)), 3),
                  sat_mean=round(float(hsv[:, 1].mean()), 3), sat_p90=round(float(np.percentile(hsv[:, 1], 90)), 3),
                  mean_rgb=[round(float(x)) for x in mean], warm=round(float(mean[0] - mean[2])), top=top)
json.dump(out, open(AN / "stats.json", "w"), indent=1)
for i, v in out.items(): print(i, v)
