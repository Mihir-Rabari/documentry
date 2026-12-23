#!/usr/bin/env python3
"""Generate index.html and compositions/beat-*.html from script/shots.json + words.json.
Run: python3 scripts/build_comp.py   (then scripts/apply_treatment.sh for the photo grade)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from comp_lib import *
from recipes import RECIPES
from palette import INK

def cap_edge(b):
    """Caption comps split between words (not on shot starts, which lead the voice), so no card is cut."""
    if b == keys[0]:
        return 0.0
    st = TIMING["beats"][str(b)]["start"] - 0.3
    i = next(i for i, w in enumerate(WORDS) if w["start"] >= st)
    return round((WORDS[i - 1]["end"] + WORDS[i]["start"]) / 2, 3)


beats = {}
for s in SHOTS:
    beats.setdefault(s["beat"], []).append(s)
keys = sorted(beats)
MAXN = 3  # shots per composition (a text card with its cut pieces is never split, a dissolve never crosses a composition)

# Scenes: groups of consecutive shots. A text card and the picture pieces under it stay together; the boundary between two
# scenes is never a dissolve (the outgoing shot has to stay under the incoming one inside one composition).
units, i = [], 0
while i < len(SHOTS):
    j = i + 1
    while j < len(SHOTS) and SHOTS[j]["recipe"] == "cut":
        j += 1
    units.append(SHOTS[i:j])
    i = j
groups, cur = [], []
for u in units:
    if cur and len(cur) + len(u) > MAXN and u[0].get("tr") != "dissolve":
        groups.append(cur)
        cur = []
    cur += u
groups.append(cur)
scenes, caps = [], []
for n, grp in enumerate(groups):
    t0 = grp[0]["t0"]
    t1 = groups[n + 1][0]["t0"] if n + 1 < len(groups) else FILM
    S = Scene("s%02d" % (n + 1), t0, t1)
    for k, spec in enumerate(grp):
        nxt = grp[k + 1] if k + 1 < len(grp) else (groups[n + 1][0] if n + 1 < len(groups) else None)
        nxt_t0 = nxt["t0"] if nxt else t1
        gi = SHOTS.index(spec)
        prev = SHOTS[gi - 1] if gi > 0 else None
        sh = S.shot(spec, nxt_t0, prev, grp[k + 1] if k + 1 < len(grp) else None)
        RECIPES[spec["recipe"]](sh)
        S.seal(sh)
    scenes.append(S)
for n, b in enumerate(keys):
    C = Scene("caps%02d" % b, cap_edge(b), cap_edge(keys[n + 1]) if n + 1 < len(keys) else FILM)
    C.captions()
    caps.append(C)

FX = Scene("fx", 0, FILM)
FX.overlays(SHOTS)
(ROOT / "compositions").mkdir(exist_ok=True)
for old in (ROOT / "compositions").glob("*.html"):
    old.unlink()
hosts = ""
CAPTIONS = "--no-captions" not in sys.argv   # always-on word captions are part of the style
for S, tr in [(x, 1) for x in scenes] + [(FX, 3)] + ([(x, 5) for x in caps] if CAPTIONS else []):
    (ROOT / "compositions" / ("%s.html" % S.sid)).write_text(S.render())
    hosts += ('    <div id="%s" data-composition-id="%s" data-composition-src="compositions/%s.html" data-start="%s" data-duration="%s" '
              'data-track-index="%d" data-width="1920" data-height="1080"></div>\n' % (S.sid, S.sid, S.sid, f3(S.t0), f3(S.t1 - S.t0), tr))
html = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>Remy (@RemyBriefs) reel</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: {INK}; }}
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
