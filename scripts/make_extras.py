#!/usr/bin/env python3
"""Upload extras: captions (script/captions.srt from words.json) and the thumbnail (assets/thumbnail.png)."""
import json
import re
from pathlib import Path
from common import ROOT

words = json.loads((ROOT / "assets/audio/vo/words.json").read_text())


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


cues, cur = [], []
for w in words:
    if cur and (w["start"] - cur[-1]["end"] > 0.6 or len(cur) >= 12 or re.search(r"[.!?]$", cur[-1]["text"])):
        cues.append(cur)
        cur = []
    cur.append(w)
if cur:
    cues.append(cur)
out = []
for i, c in enumerate(cues, 1):
    end = c[-1]["end"] + 0.15
    out.append(f"{i}\n{ts(c[0]['start'])} --> {ts(end)}\n{' '.join(x['text'] for x in c)}\n")
(ROOT / "script/captions.srt").write_text("\n".join(out))
print("captions.srt", len(cues), "cues")

from PIL import Image, ImageDraw, ImageFont
B = M = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"   # variable font, bold set below
if not Path(B).exists():
    print("no Noto font, thumbnail skipped")
else:
    def bold(n):
        f = ImageFont.truetype(B, n)
        f.set_variation_by_axes([800])
        return f

    im = Image.new("RGB", (1280, 720), "#D5D9DB")
    d = ImageDraw.Draw(im)
    d.text((60, 40), "$50", font=bold(330), fill="#FF4B1F")
    d.text((70, 430), "27 YEARS OLD", font=bold(78), fill="#0F1214")
    d.rectangle((40, 560, 1240, 680), fill="#0F1214")
    line = next(l for l in (ROOT / "assets/code/openbsd_sack.c.txt").read_text().split("\n")[1:] if "SEQ_LT(sack.start, tp->snd_una)" in l).strip()
    d.text((70, 592), line, font=ImageFont.truetype(M, 40), fill="#F2F3F3")
    im.save(ROOT / "assets/thumbnail.png")
    print("thumbnail.png")
