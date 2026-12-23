#!/usr/bin/env python3
"""Motion metric: snapshot the film every STEP seconds, diff consecutive frames (caption lane and timecode masked),
and report any 2 s window where the picture barely changes.

usage: python3 scripts/motion_metric.py [--step 1.0] [--chunk 60] [--thr 1.2] [--from 0] [--to 415]
Frames are cached in assets/_raw/motion/ (git-ignored) so the run can be resumed across calls.
Pass/fail: exit 1 if any 2 s window (two consecutive diffs) has mean abs diff below --thr (0..255 grey scale).
"""
import argparse, subprocess, sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "assets/_raw/motion"
ap = argparse.ArgumentParser()
ap.add_argument("--step", type=float, default=1.0)
ap.add_argument("--chunk", type=int, default=60)
ap.add_argument("--thr", type=float, default=0.3)
ap.add_argument("--from", dest="a", type=float, default=0.0)
ap.add_argument("--to", dest="b", type=float, default=437.0)
ap.add_argument("--report-only", action="store_true")
ap.add_argument("--video", help="extract frames from this mp4 with ffmpeg instead of hyperframes snapshot")
args = ap.parse_args()
D.mkdir(parents=True, exist_ok=True)
times = [round(args.a + i * args.step, 2) for i in range(int((args.b - args.a) / args.step) + 1)]
name = lambda t: D / ("at-%ss.png" % ("%g" % t))
todo = [t for t in times if not name(t).exists()]
if args.video and todo:
    for t in todo:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%g" % t, "-i", args.video, "-frames:v", "1", "-vf", "scale=384:216", str(name(t))], check=True)
elif not args.report_only:
    for i in range(0, len(todo), args.chunk):
        grp = todo[i:i + args.chunk]
        subprocess.run(["npx", "-y", "hyperframes@0.9.100", "snapshot", "--no-end", "--keep", "-o", str(D), "--at", ",".join("%g" % t for t in grp)],
                       cwd=ROOT, capture_output=True, text=True)
        print("captured", grp[0], "-", grp[-1], flush=True)
        if len(todo) > args.chunk * 3 and i // args.chunk >= 5:
            print("partial run, call again to resume"); break

def load(t):
    p = name(t)
    if not p.exists():
        return None
    im = Image.open(p).convert("L").resize((192, 108))
    a = np.asarray(im, dtype=np.float32)
    a[88:101, :] = 0  # caption lane y 884..1000 of 1080
    a[:12, :] = 0     # top bar, timecode
    return a

prev, diffs = None, []
for t in times:
    a = load(t)
    if a is None:
        continue
    if prev is not None:
        diffs.append((t, float(np.abs(a - prev[1]).mean())))
    prev = (t, a)
bad = [(diffs[i][0], diffs[i][1], diffs[i + 1][1]) for i in range(len(diffs) - 1) if diffs[i][1] < args.thr and diffs[i + 1][1] < args.thr]
vals = [d for _, d in diffs]
print("frames compared: %d, step %.2fs, min diff %.2f, median %.2f" % (len(vals), args.step, min(vals) if vals else 0, float(np.median(vals)) if vals else 0))
if bad:
    print("STATIC 2 s WINDOWS (t, diff1, diff2):")
    for b in bad:
        print("  %.1f  %.2f  %.2f" % b)
    sys.exit(1)
print("OK: no 2 s window below threshold %.2f" % args.thr)
