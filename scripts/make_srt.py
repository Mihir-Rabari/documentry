#!/usr/bin/env python3
"""Write script/captions.srt from assets/audio/vo/words.json: one cue per sentence, long sentences split into equal chunks of at most 14 words."""
import json
import re
from common import ROOT

W = json.loads((ROOT / "assets/audio/vo/words.json").read_text())


def ts(x):
    ms = int(round(x * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


sentences, cur = [], []
for w in W:
    cur.append(w)
    if re.search(r"[.?!]$", w["text"]):
        sentences.append(cur)
        cur = []
if cur:
    sentences.append(cur)
cues = []
for snt in sentences:  # long sentences become equal chunks of at most 14 words (no one-word leftovers)
    k = -(-len(snt) // 14)
    size = -(-len(snt) // k)
    cues += [snt[i:i + size] for i in range(0, len(snt), size)]
BEATS = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())["beats"].values()


def speech_start(t):
    """Words the aligner could not match before a beat's first anchor are interpolated from the beat window start
    (inside the lead silence). Never start a cue before the beat's speech actually starts."""
    for b in BEATS:
        if b["window"][0] <= t < b["start"]:
            return b["start"]
    return t


out = []
starts = [speech_start(c[0]["start"]) for c in cues]
for i, c in enumerate(cues):
    nxt = starts[i + 1] if i + 1 < len(cues) else 1e9
    end = min(max(c[-1]["end"] + 0.2, starts[i] + 0.8), nxt)
    out.append("%d\n%s --> %s\n%s\n" % (i + 1, ts(starts[i]), ts(end), " ".join(w["text"] for w in c)))
(ROOT / "script" / "captions.srt").write_text("\n".join(out), encoding="utf-8")
print(len(cues), "cues")
