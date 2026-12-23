#!/usr/bin/env python3
"""Fern-style shot recipes (see script/STYLE.md). Each takes a comp_lib.Shot and emits HTML + GSAP calls.
Rules: no recipe moves faster than a slow drift, text fades (never slams), one accent colour at most, 8 to 14 s typical.
Marker syntax in SCRIPT.md: [S recipe|key:value|...]. Common keys: text, kicker, label, img, src.
Safe area: x 96..1824, y 90..990. Caption lane (if enabled) is y 960..1010."""
import json
import math
from comp_lib import *


def done(sh):
    sh.chrome(sh.args.get("kicker"), (sh.args.get("img", "").split(",")[0] or None), sh.args.get("src"))
    sh.trans()


def negative_space_title(sh):
    """Near-empty frame, one small serif line and a hairline rule, slow fade. Used for pauses, chapter openers."""
    a = sh.args
    short = sh.dur < 5.5
    sh.bg()
    if a.get("kicker"):
        sh.title(a["kicker"], 240, 420, 1500, 28, 0.5 if short else 1.2, DIM, "sans")
    sh.title(a.get("text", ""), 240, 490, 1440, int(a.get("size", 72)), 0.7 if short else 2.0, d=1.2 if short else 1.6)
    sh.rule(240, 474, 120, 0.4 if short else 1.0, 1.2 if short else 2.0, ACCENT)
    sh.ft(".ti%d" % (len(sh.parts) - 2), 0, sh.dur, "x:0", "x:-24", "sine.inOut")
    sh.ft(".ti%d" % (len(sh.parts) - 3), 0, sh.dur, "x:0", "x:-24", "sine.inOut")
    done(sh)


def map_push(sh):
    """Dark world map (original graticule, no third-party geometry) with a slow push-in toward a marked point.
    args: x, y (0..1 position of the point), label, text."""
    a = sh.args
    px, py = float(a.get("x", 0.55)) * 1920, float(a.get("y", 0.4)) * 1080
    sh.bg()
    lines = "".join('<line x1="0" y1="%d" x2="1920" y2="%d" stroke="%s" stroke-opacity=".16"/>' % (y, y, PAPER) for y in range(0, 1081, 90))
    lines += "".join('<line x1="%d" y1="0" x2="%d" y2="1080" stroke="%s" stroke-opacity=".16"/>' % (x, x, PAPER) for x in range(0, 1921, 120))
    sh.h('<div class="abs mapw" style="left:0;top:0;width:1920px;height:1080px;transform-origin:%dpx %dpx"><svg width="1920" height="1080">%s'
         '<circle class="mp" cx="%d" cy="%d" r="7" fill="%s"/><circle class="mr" cx="%d" cy="%d" r="7" fill="none" stroke="%s" stroke-width="2"/></svg></div>'
         % (px, py, lines, px, py, ACCENT, px, py, ACCENT))
    sh.ft(".mapw", 0, sh.dur, "scale:1;x:0;y:0", "scale:1.6;x:0;y:0", "sine.inOut")
    sh.ft(".mp", 1.0, 1.2, "opacity:0", "opacity:1", "sine.out")
    sh.rep(".mr", 1.2, max(1.0, sh.dur - 1.2), "scale:1;opacity:.7;transformOrigin:50% 50%", "scale:5;opacity:0", 3.0, "sine.out")
    sh.title(a.get("label", ""), 140, 900, 1640, 28, 1.6, PAPER, "sans")
    done(sh)


def document_reveal(sh):
    """An original, recreated and redacted document on a slow drift. args: title, rows (| separated text lines), redact (row indexes)."""
    a = sh.args
    rows = [r for r in a.get("rows", "").split("|") if r]
    red = {int(i) for i in a.get("redact", "").split(",") if i}
    sh.bg()
    body = "".join(
        ('<div class="dr" data-layout-ignore style="margin:0 0 26px;height:38px;background:#070707;color:#070707;overflow:hidden">%s</div>' % ("&#9608;" * min(len(r), 30)))
        if i in red else
        ('<div class="dr" style="margin:0 0 26px;height:38px;font-size:28px">%s</div>' % esc(r))
        for i, r in enumerate(rows))
    sh.h('<div class="abs docw" style="left:560px;top:200px;width:800px;height:620px;background:#1B1B1C;border:1px solid #333;padding:64px 70px;'
         'font-family:\'IBM Plex Mono\',monospace;font-size:22px;color:%s"><div class="sans" style="font-size:28px;letter-spacing:.1em;color:%s;margin-bottom:46px">%s</div>%s</div>'
         % (PAPER, ACCENT, esc(a.get("title", "RECONSTRUCTION")), body))
    sh.ft(".docw", 0.3, 1.8, "opacity:0", "opacity:1", "sine.out")
    sh.ft(".docw", 0, sh.dur, "y:40;scale:1", "y:-30;scale:1.05", "sine.inOut")
    sh.ft(".dr", 1.0, 2.5, "opacity:0", "opacity:1", "sine.out", "stagger:%s" % f3(min(0.5, 3.0 / max(1, len(rows)))))
    sh.title("Recreated for illustration. Not an original document.", 560, 984, 1360, 28, 1.5, DIM, "sans")
    done(sh)


def timeline_rule(sh):
    """A single horizontal hairline with dated ticks that appear one after another. args: events (date~label | ...)."""
    ev = [e.rsplit("~", 1) for e in sh.args.get("events", "").split("|") if e]
    n = max(1, len(ev))
    sh.bg()
    sh.rule(160, 540, 1600, 0.3, 2.0, DIM)
    ts = sh.vt(n, lo=1.2)
    for i, (d, l) in enumerate(ev):
        x = 330 + int(i * 1260 / max(1, n - 1)) if n > 1 else 960
        up = i % 2 == 0
        sh.h('<div class="abs ev ev%d" style="left:%dpx;top:%dpx;width:440px;margin-left:-220px;text-align:center"><div class="sans" style="font-size:28px;letter-spacing:.1em;color:%s">%s</div>'
             '<div class="serif" style="font-size:36px;margin-top:8px">%s</div></div><i class="abs tk tk%d" style="left:%dpx;top:528px;width:2px;height:24px;background:%s"></i>'
             % (i, x, 400 if up else 590, ACCENT, esc(d), esc(l), i, x, ACCENT))
        sh.ft(".ev%d" % i, ts[i], 1.6, "opacity:0;y:10", "opacity:1;y:0", "sine.out")
        sh.ft(".tk%d" % i, ts[i], 1.0, "opacity:0", "opacity:1", "sine.out")
    sh.ft(".ev", 0, sh.dur, "x:0", "x:-18", "sine.inOut")
    sh.ft(".tk", 0, sh.dur, "x:0", "x:-18", "sine.inOut")
    done(sh)


def globe_arcs(sh):
    """Seekable Three.js wireframe globe, slow rotation and dolly, amber arcs drawn by timeline progress.
    args: arcs (lat,lon,lat,lon;...). Three.js is vendored at assets/vendor/three.min.js (loaded once in index.html)."""
    arcs = [[float(v) for v in a.split(",")] for a in sh.args.get("arcs", "1,103,40,-74;25,55,51,0").split(";") if a]
    sh.bg()
    cid = "gl_" + sh.sid
    sh.h('<canvas id="%s" class="abs" width="1920" height="1080" style="left:0;top:0"></canvas>' % cid)
    sh.j("globe('#%s',%s,%s,%s,%s);" % (cid, sh.t(0), f3(sh.dur), json.dumps(arcs), f3(sh.i * 0.7)))
    sh.h('<div data-layout-allow-occlusion class="vig"></div>')
    if sh.args.get("label"):
        sh.title(sh.args["label"], 140, 900, 1640, 28, 1.5, PAPER, "sans")
    done(sh)


def ledger_scroll(sh):
    """A column of rows (addresses, amounts) rising slowly, one highlighted in amber. args: rows (| separated), hi (index)."""
    rows = [r for r in sh.args.get("rows", "").split("|") if r]
    hi = int(sh.args.get("hi", -1))
    sh.bg()
    body = "".join('<div class="mono lr" style="font-size:30px;height:64px;color:%s;border-bottom:1px solid #2a2a2b;width:1000px">%s</div>' % (ACCENT if i == hi else DIM, esc(r)) for i, r in enumerate(rows))
    sh.h('<div class="abs ledw" style="left:460px;top:420px">%s</div>' % body)
    sh.ft(".ledw", 0.3, 1.8, "opacity:0", "opacity:1", "sine.out")
    sh.ft(".ledw", 0, sh.dur, "y:260", "y:-%d" % (64 * max(0, len(rows) - 4) + 80), "sine.inOut")
    sh.h('<div data-layout-allow-occlusion class="vig"></div>')
    done(sh)


def flow_diagram(sh):
    """Boxes and hairline arrows that draw left to right. args: nodes (label | label | ...), text."""
    nodes = [n for n in sh.args.get("nodes", "").split("|") if n]
    n = max(1, len(nodes))
    sh.bg()
    ts = sh.vt(n, lo=1.0)
    gap = 1500 // n
    for i, lab in enumerate(nodes):
        x = 210 + i * gap
        sh.h('<div class="abs nd nd%d serif" style="left:%dpx;top:500px;width:%dpx;height:90px;border:1px solid %s;display:flex;align-items:center;justify-content:center;font-size:28px">%s</div>'
             % (i, x, gap - 90, DIM, esc(lab)))
        sh.ft(".nd%d" % i, ts[i], 1.4, "opacity:0", "opacity:1", "sine.out")
        if i + 1 < n:
            sh.h('<i class="abs ar ar%d" style="left:%dpx;top:545px;width:80px;height:2px;background:%s;transform-origin:0 50%%"></i>' % (i, x + gap - 90, ACCENT))
            sh.ft(".ar%d" % i, ts[i] + 0.6, 1.2, "scaleX:0", "scaleX:1", "power2.inOut")
    sh.ft(".nd", 0, sh.dur, "x:0", "x:-18", "sine.inOut")
    sh.ft(".ar", 0, sh.dur, "x:0", "x:-18", "sine.inOut")
    if sh.args.get("text"):
        sh.title(sh.args["text"], 210, 760, 1500, 34, 2.0)
    done(sh)


def reconstruction_3d(sh):
    """Three.js abstract corridor / vault of receding frames, camera pushes through slowly. args: label."""
    sh.bg()
    cid = "rc_" + sh.sid
    sh.h('<canvas id="%s" class="abs" width="1920" height="1080" style="left:0;top:0"></canvas>' % cid)
    sh.j("corridor('#%s',%s,%s);" % (cid, sh.t(0), f3(sh.dur)))
    sh.h('<div data-layout-allow-occlusion class="vig"></div>')
    if sh.args.get("label"):
        sh.title(sh.args["label"], 140, 900, 1640, 28, 1.5, PAPER, "sans")
    done(sh)


def photo_still(sh):
    """A licensed image, desaturated, very slow push. args: img, text (optional), src."""
    sh.bg(first := (sh.args.get("img", "").split(",")[0] or None))
    if sh.args.get("text"):
        sh.title(sh.args["text"], 140, 860, 1200, 40, 1.4)
    done(sh)


RECIPES = {f.__name__: f for f in [negative_space_title, map_push, document_reveal, timeline_rule, globe_arcs,
                                   ledger_scroll, flow_diagram, reconstruction_3d, photo_still]}
