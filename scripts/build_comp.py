#!/usr/bin/env python3
"""Generate index.html and compositions/beat-*.html from script/shots.json + words.json.
Run: python3 scripts/build_comp.py   (then scripts/apply_treatment.sh for the photo grade)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from comp_lib import *
from recipes import RECIPES

beats = {}
for s in SHOTS:
    beats.setdefault(s["beat"], []).append(s)
keys = sorted(beats)
MAXN = 3  # shots per composition: keeps heavy-overlay elements per file low (hyperframes lint)
scenes, caps = [], []
for n, b in enumerate(keys):
    bt0 = beats[b][0]["t0"]
    bt1 = beats[keys[n + 1]][0]["t0"] if n + 1 < len(keys) else FILM
    shots = beats[b]
    nchunk = -(-len(shots) // MAXN)
    per = -(-len(shots) // nchunk)
    for c in range(nchunk):
        grp = shots[c * per:(c + 1) * per]
        t0 = grp[0]["t0"]
        t1 = shots[(c + 1) * per]["t0"] if (c + 1) * per < len(shots) else bt1
        S = Scene("b%02d%s" % (b, "abcdefgh"[c]), t0, t1)
        for k, spec in enumerate(grp):
            nxt = grp[k + 1]["t0"] if k + 1 < len(grp) else t1
            sh = S.shot(spec, nxt)
            RECIPES[spec["recipe"]](sh)
            S.seal(sh)
        scenes.append(S)
    C = Scene("caps%02d" % b, bt0, bt1)
    C.captions()
    caps.append(C)

(ROOT / "compositions").mkdir(exist_ok=True)
for old in (ROOT / "compositions").glob("*.html"):
    old.unlink()
hosts = ""
CAPTIONS = "--captions" in sys.argv   # burned-in subtitles are off by default (Fern style); captions.srt ships separately
for S, tr in [(x, 1) for x in scenes] + ([(x, 5) for x in caps] if CAPTIONS else []):
    (ROOT / "compositions" / ("%s.html" % S.sid)).write_text(S.render())
    hosts += ('    <div id="%s" data-composition-id="%s" data-composition-src="compositions/%s.html" data-start="%s" data-duration="%s" '
              'data-track-index="%d" data-width="1920" data-height="1080"></div>\n' % (S.sid, S.sid, S.sid, f3(S.t0), f3(S.t1 - S.t0), tr))
html = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>The $6.3 Billion Binance Hack | Remy</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="assets/vendor/three.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0E0E0F; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{f3(FILM)}" data-width="1920" data-height="1080">
{hosts}      <audio id="a-master" src="assets/audio/mix/master.wav" data-start="0" data-duration="{f3(FILM)}" data-track-index="2" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
(ROOT / "index.html").write_text(html)
print("scenes:", [(S.sid, round(S.t0, 2), round(S.t1, 2), S.n) for S in scenes], "caption comps:", len(caps))
