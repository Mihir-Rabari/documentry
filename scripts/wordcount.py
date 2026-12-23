#!/usr/bin/env python3
"""Count spoken words in script/SCRIPT.md.

Narration lines start with 'VO: '. Text in [square brackets] (pause markers,
direction) and anything else in the file is ignored. Also prints per-beat counts
and checks for em dashes.
"""
import re
import sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else "script/SCRIPT.md")
text = path.read_text(encoding="utf-8")
beat = "?"
total = 0
silence = 0.0
WPS = 2.77        # Kokoro am_michael at speed 1.1, measured: 224 words in 81 s
GAP_SCALE = 1.0
rows = []
for line in text.splitlines():
    m = re.match(r"^##+\s+(Beat\s+\d+)", line)
    if m:
        beat = m.group(1)
    if line.startswith("VO: "):
        vo = re.sub(r"\[[^\]]*\]", " ", line[4:])
        n = len(vo.split())  # same as `wc -w` on the narration text
        rows.append((beat, n))
        total += n
        # silence: explicit [pause Xs] and [lead Xs] (make_vo scales pauses by --gap-scale, default 0.8),
        # plus a default gap of 0.32 s after each sentence that has no explicit pause
        explicit = [float(x) for x in re.findall(r"\[pause\s+([\d.]+)s\]", line)]
        lead = [float(x) for x in re.findall(r"\[lead\s+([\d.]+)s\]", line)]
        sentences = len(re.findall(r"[.!?](?:\s|$)", vo))
        silence += GAP_SCALE * sum(explicit) + sum(lead) + GAP_SCALE * 0.18 * max(0, sentences - len(explicit))
per = {}
for b, n in rows:
    per[b] = per.get(b, 0) + n
for b, n in per.items():
    print(f"{b}: {n}")
print(f"TOTAL spoken words: {total}")
est = total / WPS + silence
print(f"est. runtime: {total / WPS:.0f} s speech at {WPS} w/s + {silence:.0f} s designed silence = {est:.0f} s")
if "\u2014" in text:
    print("ERROR: em dash found")
    sys.exit(1)
sys.exit(0 if 60 <= est <= 120 else 2)
