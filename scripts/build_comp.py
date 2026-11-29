#!/usr/bin/env python3
"""Generate index.html and compositions/*.html from the narration timing. Run: python3 scripts/build_comp.py"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from comp_lib import *
import scenes_a, scenes_b, scenes_c

B = {int(k): v for k, v in TIMING["beats"].items()}
title_t = round(B[1]["end"] + 0.8, 3)
bounds = dict(cold=(0.0, title_t), title=(title_t, B[3]["start"]), ch1=(B[3]["start"], B[4]["start"]), ch2=(B[4]["start"], B[5]["start"]),
              ch3=(B[5]["start"], B[6]["start"]), v1=(B[6]["start"], B[7]["start"]), ch4=(B[7]["start"], B[8]["start"]),
              ch5=(B[8]["start"], B[9]["start"]), ch6=(B[9]["start"], B[10]["start"]), v2=(B[10]["start"], FILM))
scenes = [
    scenes_a.build_cold(bounds["cold"][1]),
    scenes_a.build_title(*bounds["title"]),
    scenes_a.build_ch1(*bounds["ch1"]),
    scenes_b.build_ch2(*bounds["ch2"]),
    scenes_b.build_ch3(*bounds["ch3"]),
    scenes_b.build_valley1(*bounds["v1"]),
    scenes_c.build_ch4(*bounds["ch4"]),
    scenes_c.build_ch5(*bounds["ch5"]),
    scenes_c.build_ch6(*bounds["ch6"]),
    scenes_c.build_v2(*bounds["v2"]),
]
(ROOT / "compositions").mkdir(exist_ok=True)
hosts = ""
for k, S in enumerate(scenes):
    (ROOT / "compositions" / ("%s.html" % S.sid)).write_text(S.render())
    hosts += (
        f'    <div id="{S.sid}" data-composition-id="{S.sid}" data-composition-src="compositions/{S.sid}.html" data-start="{f3(S.t0)}" '
        f'data-duration="{f3(S.t1 - S.t0)}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>\n'
    )
html = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>The $50 Bug: What AI Actually Changed in 2026</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #D5D9DB; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{f3(FILM)}" data-width="1920" data-height="1080">
{hosts}      <audio id="a-voice" src="assets/audio/mix/vo.wav" data-start="0" data-duration="{f3(FILM)}" data-track-index="2" data-volume="1"></audio>
      <audio id="a-music" src="assets/audio/mix/music.wav" data-start="0" data-duration="{f3(FILM)}" data-track-index="3" data-volume="1"></audio>
      <audio id="a-sfx" src="assets/audio/mix/sfx.wav" data-start="0" data-duration="{f3(FILM)}" data-track-index="4" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
(ROOT / "index.html").write_text(html)
print("scenes:", [(S.sid, round(S.t0, 2), round(S.t1, 2), S.n) for S in scenes])
