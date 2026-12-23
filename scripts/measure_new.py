#!/usr/bin/env python3
"""Measure the RENDERED film with the same detectors used on the references (ref_deepstudy.stage_cuts, ref_capchange):
cut detection on 320x180 frames, caption-ROI change events at full resolution (white text), caption bbox height and position,
offset to Whisper word onsets. Writes analysis/new_measure_v4.json. Needs numpy, scipy (venv python).
usage: python3 scripts/measure_new.py [film.mp4]"""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from common import ROOT

FF = str(ROOT.parent / "_ref/bin/ffmpeg")
film = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "renders/raw.mp4"
FPS = 30.0
words = json.loads((ROOT / "assets/audio/vo/words.json").read_text())
ons = np.array([w["start"] for w in words])


def raw(vf, w, h):
    p = subprocess.run([FF, "-v", "error", "-i", str(film), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    return a[:a.size // (w * h) * w * h].reshape(-1, h, w)


def cuts():
    y = raw("scale=320:180:flags=area", 320, 180).astype(np.float32)
    d = np.abs(np.diff(y, axis=0))
    g = d.mean((1, 2))
    hist = np.stack([np.histogram(f, bins=32, range=(0, 255))[0] / f.size for f in y])
    hd = np.abs(np.diff(hist, axis=0)).sum(1)
    frac = (d > 24).mean((1, 2))
    med = np.array([np.median(g[max(0, k - 8):k + 9]) for k in range(len(g))])
    m = (g > np.maximum(10, 4 * med + 4)) & (frac > 0.25)
    m |= (hd > 0.35) & (g > 6)
    out, k = [], 0
    while k < len(m):
        if m[k]:
            out.append(k + 1)
            k += 3
        else:
            k += 1
    n = len(y)
    sf = [0] + out + [n]
    sl = np.array([(sf[j + 1] - sf[j]) / FPS for j in range(len(sf) - 1)])
    near = [float(np.min(np.abs(ons - c / FPS)) * 1000) for c in out]
    return dict(n_cuts=len(out), cuts_per_min=round(len(out) / (n / FPS) * 60, 1), asl=round(float(sl.mean()), 2), median_shot=round(float(np.median(sl)), 2),
                min_shot=round(float(sl.min()), 2), max_shot=round(float(sl.max()), 2), holds_ge3s=int((sl >= 3).sum()),
                cuts_within_3f_of_onset_pct=round(100 * float(np.mean([x <= 100 for x in near])), 0), cut_times=[round(c / FPS, 3) for c in out])


def captions():
    x0, y0, x1, y1 = 360, 920, 1560, 1040
    w, h = x1 - x0, y1 - y0
    a = raw("crop=%d:%d:%d:%d" % (w, h, x0, y0), w, h).astype(np.float32)
    ms, bbs = [], []
    for f in a:
        loc = ndi.uniform_filter(f, 21)
        mk = ndi.binary_dilation((f >= 225) & (f - loc >= 45), iterations=2)
        ms.append(mk)
        ys, xs = np.where(mk)
        bbs.append((xs.min() + x0, ys.min() + y0, xs.max() + x0, ys.max() + y0) if len(xs) > 80 else None)
    ev = []
    for k in range(1, len(ms)):
        u = (ms[k - 1] | ms[k]).sum()
        if u < 40:
            continue
        if (ms[k - 1] & ms[k]).sum() / u < 0.35:
            ev.append(k)
    off = [float(((k / FPS) - ons[np.argmin(np.abs(ons - k / FPS))]) * 1000) for k in ev]
    hs = [b[3] - b[1] for b in bbs if b]
    cy = [(b[1] + b[3]) / 2 / 1080 * 100 for b in bbs if b]
    bot = [1080 - b[3] for b in bbs if b]
    dur = len(a) / FPS
    return dict(changes=len(ev), swaps_per_s=round(len(ev) / dur, 2), median_offset_to_onset_ms=round(float(np.median(off)), 0),
                bbox_h_px_median=int(np.median(hs)), centre_y_pct_median=round(float(np.median(cy)), 1), bottom_margin_px_median=int(np.median(bot)),
                frames_with_caption_pct=round(100 * len(hs) / len(a), 0))


if __name__ == "__main__":
    res = dict(film=film.name, cuts=cuts(), captions=captions())
    (ROOT / "analysis/new_measure_v4.json").write_text(json.dumps(res, indent=1))
    c = dict(res["cuts"])
    c.pop("cut_times")
    print(json.dumps(dict(cuts=c, captions=res["captions"]), indent=1))
