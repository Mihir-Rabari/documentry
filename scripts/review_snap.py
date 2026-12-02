#!/usr/bin/env python3
"""Snapshot one frame per shot (1.0 s in, or mid-shot if shorter) in groups; prints the contact-sheet paths.
usage: python3 scripts/review_snap.py FIRST LAST [group=12]"""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
shots = json.loads((ROOT / "script/shots.json").read_text())["shots"]
a, b = int(sys.argv[1]), int(sys.argv[2])
g = int(sys.argv[3]) if len(sys.argv) > 3 else 12
sel = shots[a - 1:b]
for i in range(0, len(sel), g):
    grp = sel[i:i + g]
    ts = ",".join("%.2f" % (s["t0"] + min(1.1, s["dur"] * 0.55)) for s in grp)
    out = subprocess.run(["npx", "-y", "hyperframes@0.9.100", "snapshot", "--no-end", "--at", ts], cwd=ROOT, capture_output=True, text=True).stdout
    m = re.search(r"(\S+contact-sheet\.jpg)", out)
    print(grp[0]["id"], "-", grp[-1]["id"], m.group(1) if m else out[-300:])
