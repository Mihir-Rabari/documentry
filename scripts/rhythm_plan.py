#!/usr/bin/env python3
"""Cut-rhythm numbers designed in script/shots.json (interval CV, share of short shots, runs of 5 or more short cuts, onset lock).
Plan-only; the rendered film is measured by scripts/measure_new.py. Usage: python3 scripts/rhythm_plan.py"""
import json
import statistics as st
from common import ROOT

sj = json.loads((ROOT / "script/shots.json").read_text())
S, film = sj["shots"], sj["film"]
ons = [w["start"] for w in json.loads((ROOT / "assets/audio/vo/words.json").read_text())]
cuts = [s["t0"] for s in S[1:]]
iv = [b - a for a, b in zip([0] + cuts, cuts + [film])]
near = [min(abs(c - o) for o in ons) <= 0.1001 for c in cuts]
sh = [x <= 0.4001 for x in iv]
run = best = runs = 0
for x in sh + [False]:
    if x:
        run += 1
    else:
        runs += run >= 5
        best = max(best, run)
        run = 0
print("%d shots, cuts/min %.1f, ASL %.2f, CV %.2f, shots <= 0.4 s %.0f%%, runs of 5+ short %d (longest %d), cuts within 3 frames of an onset %.0f%%, >= 2 s %d, >= 3 s %d" % (
    len(S), (len(S) - 1) / film * 60, st.mean(iv), st.pstdev(iv) / st.mean(iv), 100 * sum(sh) / len(sh), runs, best, 100 * sum(near) / len(near), sum(x >= 2 for x in iv), sum(x >= 3 for x in iv)))
