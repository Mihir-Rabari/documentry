#!/usr/bin/env python3
"""Write script/captions.srt from assets/audio/vo/words.json: one cue per sentence (max 14 words)."""
import json
import re
from common import ROOT

W = json.loads((ROOT / "assets/audio/vo/words.json").read_text())


def ts(x):
    ms = int(round(x * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


cues, cur = [], []
for w in W:
    cur.append(w)
    if re.search(r"[.?!]$", w["text"]) or len(cur) >= 14:
        cues.append(cur)
        cur = []
if cur:
    cues.append(cur)
out = []
for i, c in enumerate(cues, 1):
    end = min(c[-1]["end"] + 0.2, cues[i]["start"] if False else 1e9)
    out.append("%d\n%s --> %s\n%s\n" % (i, ts(c[0]["start"]), ts(end), " ".join(w["text"] for w in c)))
(ROOT / "script" / "captions.srt").write_text("\n".join(out), encoding="utf-8")
print(len(cues), "cues")
