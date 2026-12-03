#!/usr/bin/env python3
"""Write script/CHAPTERS.txt (YouTube chapters) from the beat start times in script/shots.json.
Beats 1 and 2 (cold open and title, 23 s together) form one chapter so every chapter is at least 10 s.
Times are rounded to the nearest second. Checks the YouTube rules: first at 0:00, 3 or more chapters, each >= 10 s."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "script/shots.json").read_text())
shots = d["shots"]
end = max(s["t0"] + s["dur"] for s in shots)
TITLES = {1: "Cold open: $6.3 billion", 3: "I. The evening", 4: "II. The way in", 5: "III. The money",
          6: "IV. The withdrawals", 7: "V. Who, and what is not known", 8: "VI. The lesson", 9: "Close"}
starts = {}
for s in shots:
    starts.setdefault(s["beat"], s["t0"])
rows = [(0.0 if b == 1 else round(starts[b]), t) for b, t in TITLES.items()]
assert rows[0][0] == 0 and len(rows) >= 3
for (a, _), (b, _) in zip(rows, rows[1:] + [(end, "")]):
    assert b - a >= 10, (a, b)
fmt = lambda t: "%d:%02d" % (int(t) // 60, int(t) % 60)
txt = "".join(f"{fmt(t)} {name}\n" for t, name in rows)
(ROOT / "script/CHAPTERS.txt").write_text(txt)
print(txt, end="")
