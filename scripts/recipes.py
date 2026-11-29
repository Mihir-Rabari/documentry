#!/usr/bin/env python3
"""The 21 motion recipes of script/SPEC.md section 4. Each takes a Shot (comp_lib.Shot) and emits HTML + GSAP calls.
Safe content area: y 120 to 860 (caption lane is y 884 to 1000, credit/source line y 1032)."""
import json
import math
from comp_lib import *
from comp_data import LINES, BARS, TOP10


def numspec(num):
    v = float(num)
    if "." in num:
        d = len(num.split(".")[1])
        return v, "d%d" % d, ("%." + str(d) + "f") % v
    return v, ("c" if v >= 1000 else "i"), ("{:,}".format(int(v)) if v >= 1000 else str(int(v)))


def lbl(sh, text, x, y, size=34, color=CYAN, at=0.15, w=1100):
    sh.h('<div class="abs mono lb" style="left:%dpx;top:%dpx;font-size:%dpx;font-weight:600;letter-spacing:.08em;color:%s;white-space:normal;width:%dpx;line-height:1.25">%s</div>'
         % (x, y, size, color, w, chars(text, "lc")))
    sh.ft(".lc", at, 0.01, "opacity:0", "opacity:1", "none", "stagger:%s" % f3(min(0.03, 0.9 / max(1, len(text)))))


def finish(sh, kicker=None, photo=None, src=None):
    sh.chrome(kicker, photo, src)
    sh.trans()


def first_img(sh):
    return sh.args.get("img", "").split(",")[0] or None


# ------------------------------------------------------------------------------------------- photo recipes
def zoom_crop(sh):
    a, d = sh.args, sh.dur
    img = first_img(sh)
    sh.bg(img, 0.28, (1.0, 1.34, 0, 0, -85, 20))
    cx, cy = 1210, 480
    sh.h('<div class="abs" id="%s-ret" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx"></div>' % (sh.sid, cx - 380, cy - 240, 760, 480))
    for k, (l, t) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        bw = "border-%s:8px solid %s;border-%s:8px solid %s;" % ("left" if not l else "right", HOT, "top" if not t else "bottom", HOT)
        sh.h('<div data-layout-allow-occlusion class="brk bk%d" style="left:%dpx;top:%dpx;%s"></div>' % (k, cx - 380 + l * 690, cy - 240 + t * 410, bw))
    sh.h('<div class="abs" id="%s-cx" style="left:%dpx;top:%dpx;width:80px;height:6px;background:%s"></div>' % (sh.sid, cx - 40, cy - 3, HOT))
    sh.h('<div class="abs" id="%s-cy" style="left:%dpx;top:%dpx;width:6px;height:80px;background:%s"></div>' % (sh.sid, cx - 3, cy - 40, HOT))
    sh.h('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:28px;color:%s;font-weight:600;letter-spacing:.1em">ZOOM <span class="zv">1.00</span>X  TARGET LOCKED</div>' % (cx - 380, cy - 292, HOT))
    # reticle tightens
    for k, (l, t) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        dx0, dy0 = (-1 if not l else 1) * 170, (-1 if not t else 1) * 110
        sh.ft(".bk%d" % k, 0.1, d * 0.7, "x:%d;y:%d;opacity:0" % (dx0 * 0.3, dy0 * 0.3), "x:%d;y:%d;opacity:1" % (dx0 * -0.9, dy0 * -0.9), "power3.inOut")
    sh.cnt(".zv", 1.0, 1.34, 0, d, "d2", "power3.inOut")
    sh.ft("#%s-cx" % sh.sid, 0.2, d, "rotation:0;opacity:1", "rotation:180;opacity:1", "none")
    sh.ft("#%s-cy" % sh.sid, 0.2, d, "rotation:0;opacity:1", "rotation:180;opacity:1", "none")
    sh.plate(70, 560, 1150, 300, INK, 0.8, 0.25)
    sh.headline(a.get("text", ""), 120, 590, 1050, 250, cap=170)
    sh.flash(0.0)
    sh.flash(sh.mid())
    finish(sh, a.get("kicker"), img)


def photo_push(sh):
    a, d = sh.args, sh.dur
    img = first_img(sh)
    sh.bg(img, 0.45, (1.0, 1.24, 30, 10, -50, -10))
    sh.h('<div class="abs lg" id="%s-ol" style="left:0;top:120px;font-size:430px;color:transparent;-webkit-text-stroke:3px %s;opacity:.18">%s</div>' % (sh.sid, PAPER, esc(a.get("kicker", ""))))
    sh.ft("#%s-ol" % sh.sid, 0, d, "x:300", "x:-500", "none")
    sh.h('<div class="abs mono" id="%s-chev" style="left:0;top:690px;font-size:90px;color:%s;opacity:.28">%s</div>' % (sh.sid, HOT, ">>> " * 40))
    sh.ft("#%s-chev" % sh.sid, 0, d, "x:-400", "x:200", "none")
    sh.headline(a.get("text", ""), 110, 300, 1700, 330, cap=330)
    sh.flash(sh.mid())
    finish(sh, a.get("kicker"), img)


def photo_pan(sh):
    a, d = sh.args, sh.dur
    img = first_img(sh)
    sgn = 1 if sh.i % 2 else -1
    sh.bg(img, 0.2, (1.28, 1.28, 250 * sgn, 0, -250 * sgn, 0, "lin"))
    for k in range(6):
        sh.h('<div class="abs" id="%s-vl%d" style="left:%dpx;top:0;width:3px;height:1080px;background:%s;opacity:.35"></div>' % (sh.sid, k, 200 + k * 300, PAPER))
        sh.ft("#%s-vl%d" % (sh.sid, k), 0, d, "x:0", "x:%d" % (-(60 + k * 40) * sgn), "none")
    sh.plate(60, 520, 1330, 340, INK, 0.72, 0.2)
    sh.headline(a.get("text", ""), 110, 550, 1230, 280, cap=190)
    sh.flash(0)
    finish(sh, a.get("kicker"), img)


def photo_mask(sh):
    a, d = sh.args, sh.dur
    img = first_img(sh)
    sh.bg(None)
    if sh.i % 2 == 0:
        sh.h('<div class="phw" id="%s-mk"><img class="ph" src="%s" alt=""></div>' % (sh.sid, img_src(img)))
        sh.ft("#%s-mk" % sh.sid, 0.05, 0.95, "clipPath:circle(0% at 60% 45%)", "clipPath:circle(150% at 60% 45%)", "power3.out")
    else:
        sl = "".join('<div class="abs sl%d" style="left:%dpx;top:0;width:321px;height:1080px;overflow:hidden"><img class="ph" style="left:-%dpx" src="%s" alt=""></div>' % (k, k * 320, k * 320, img_src(img)) for k in range(6))
        sh.h('<div class="phw" id="%s-mk">%s</div>' % (sh.sid, sl))
        for k in range(6):
            sh.ft(".sl%d" % k, 0.05 + k * 0.07, 0.6, "clipPath:inset(%s)" % ("100% 0 0 0" if k % 2 else "0 0 100% 0"), "clipPath:inset(0% 0 0 0)", "power3.out")
    sh.ft("#%s-mk" % sh.sid, 0, d, "scale:1.18;x:40", "scale:1.0;x:-40", "none", "")
    sh.h('<div class="scrim" style="background:linear-gradient(0deg,rgba(11,15,20,.9) 0,rgba(11,15,20,.1) 55%,transparent)"></div>')
    sh.plate(60, 540, 1300, 320, INK, 0.7, 0.55)
    sh.headline(a.get("text", ""), 110, 570, 1200, 260, cap=190, at=0.6)
    finish(sh, a.get("kicker"), img)


def photo_split(sh):
    a, d = sh.args, sh.dur
    imgs = [x for x in a["img"].split(",")][:3]
    n = len(imgs)
    w = 1920 // n
    sh.bg(None)
    for k, im in enumerate(imgs):
        sh.h('<div class="abs pn pn%d" style="left:%dpx;top:0;width:%dpx;height:1080px;overflow:hidden"><div class="pni" style="position:absolute;left:0;top:0;width:%dpx;height:1080px"><img class="ph" style="left:%dpx" src="%s" alt=""></div></div>' % (k, k * w, w + 2, w + 2, -(1920 - w) // 2, img_src(im)))
        dirs = ["y:-1080", "y:1080", "x:%d" % (-w if k == 0 else w)]
        sh.ft(".pn%d" % k, 0.05 + 0.13 * k, 0.65, dirs[k % 3], "y:0;x:0", "expo.out")
        sh.ft(".pn%d .pni" % k, 0, d, "scale:1.3;x:%d" % (90 * (1 if k % 2 else -1)), "scale:1.5;x:%d" % (-90 * (1 if k % 2 else -1)), "none")
        if k:
            sh.h('<div class="abs sm" style="left:%dpx;top:0;width:8px;height:1080px;background:%s"></div>' % (k * w - 4, HOT))
            sh.ft(".sm", 0.3, 0.4, "scaleY:0;transformOrigin:50% 0%", "scaleY:1", "expo.out")
    sh.h('<div class="abs" id="%s-band" style="left:0;top:380px;width:1920px;height:320px;background:rgba(11,15,20,.82)"></div>' % sh.sid)
    sh.ft("#%s-band" % sh.sid, 0.4, 0.5, "scaleX:0", "scaleX:1", "expo.out")
    sh.headline(a.get("text", ""), 110, 400, 1700, 280, cap=250, align="center", at=0.6)
    cr = credit(imgs[0]) + ("  (+%d more in credits)" % (n - 1))
    finish(sh, a.get("kicker"), None, cr)


# ------------------------------------------------------------------------------------------- number recipes
def big_num(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.72, (1.0, 1.26, 70, 0, -70, -20))
    v, fmt, fin = numspec(a["num"])
    ulines, upx = fit_lines(a["unit"], 1060, 220, cap=100)
    uh = int(len(ulines) * upx * 0.95)
    N = int(min(520, 1060 / (0.42 * len(fin)), (850 - 250 - uh - 20) / 0.9))
    lbl(sh, a.get("label", ""), 110, 170, 34, CYAN, 0.12, 1050)
    sh.h('<div class="abs lg num" style="left:106px;top:%dpx;font-size:%dpx;color:%s;text-shadow:0 0 40px rgba(255,90,31,.55)">0</div>' % (235, N, HOT))
    sh.cnt(".num", 0, v, 0.25, min(1.4, d * 0.5), fmt, "power3.out")
    t_land = 0.25 + min(1.4, d * 0.5)
    sh.ft(".num", 0.0, t_land, "scale:.9;x:-30;transformOrigin:0% 50%", "scale:1;x:0", "expo.out")
    sh.ft(".num", t_land, max(0.3, d - t_land), "scale:1;textShadow:0 0 20px rgba(255,90,31,.3)", "scale:1.05;textShadow:0 0 60px rgba(255,90,31,.8)", "sine.inOut")
    uy = 235 + int(N * 0.9) + 10
    sh.h('<div class="abs lg un" style="left:110px;top:%dpx;font-size:%dpx;color:%s;line-height:.95;width:1100px">%s</div>' % (uy, upx, PAPER, "<br>".join(esc(x) for x in ulines)))
    sh.ft(".un", min(0.9, t_land - 0.3), 0.55, "clipPath:inset(0 100% 0 0);x:-40", "clipPath:inset(0 0% 0 0);x:0", "power3.out")
    sh.h('<div class="abs" id="%s-ul" style="left:110px;top:%dpx;width:640px;height:8px;background:%s"></div>' % (sh.sid, uy - 8, HOT))
    sh.ft("#%s-ul" % sh.sid, t_land - 0.2, 0.5, "scaleX:0;transformOrigin:0% 50%", "scaleX:1", "expo.out")
    sh.ft("#%s-ul" % sh.sid, t_land + 0.4, max(0.3, d - t_land - 0.4), "width:640", "width:1000", "none")
    sh.dial(1520, 450, 285, CYAN, 0.2)
    sh.burst(1520, 450, t_land)
    sh.flash(t_land)
    finish(sh, None, img)


def counter_hud(sh):
    a, d = sh.args, sh.dur
    sh.allow_occ = True  # rolling digit strips and scrolling chips are clipped by design
    img = a.get("img")
    sh.bg(img, 0.78, (1.04, 1.28, -40, 20, 60, -20))
    v, fmt, fin = numspec(a["num"])
    N = int(min(430, 1000 / (0.42 * len(fin))))
    lh = int(N * 0.9)
    x0, y0, x1, y1 = 100, 140, 1220, 800
    sh.h('<div data-layout-allow-occlusion class="abs" id="%s-frame" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;border:2px solid rgba(25,211,243,.35);background:rgba(11,15,20,.45)"></div>' % (sh.sid, x0, y0, x1 - x0, y1 - y0))
    for k, (l, t) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        bw = "border-%s:8px solid %s;border-%s:8px solid %s;" % ("left" if not l else "right", HOT, "top" if not t else "bottom", HOT)
        sh.h('<div data-layout-allow-occlusion class="brk bk%d" style="left:%dpx;top:%dpx;%s"></div>' % (k, x0 - 12 + l * (x1 - x0 - 58), y0 - 12 + t * (y1 - y0 - 58), bw))
        sh.ft(".bk%d" % k, 0, 0.5, "x:%d;y:%d;opacity:0" % ((-1 if not l else 1) * 90, (-1 if not t else 1) * 90), "x:0;y:0;opacity:1", "expo.out")
    sh.ft("#%s-frame" % sh.sid, 0, 0.5, "scale:1.1;opacity:0", "scale:1;opacity:1", "expo.out")
    lbl(sh, a.get("label", ""), x0 + 40, y0 + 36, 30, CYAN, 0.2, 1000)
    digs, kk = "", 0
    for ch in fin:
        if ch.isdigit():
            strip = "".join('<span data-layout-allow-occlusion style="display:block;height:%dpx;line-height:%dpx">%d</span>' % (lh, lh, q % 10) for q in range(20))
            digs += '<span style="display:inline-block;height:%dpx;overflow:hidden;vertical-align:top"><span data-layout-allow-occlusion class="odk%d" style="display:block">%s</span></span>' % (lh, kk, strip)
            sh.ft(".odk%d" % kk, 0.15 + 0.12 * kk, min(1.5, d * 0.55), "y:0", "y:-%d" % ((10 + int(ch)) * lh), "power4.out")
            kk += 1
        else:
            digs += '<span style="display:inline-block;height:%dpx;line-height:%dpx;vertical-align:top">%s</span>' % (lh, lh, esc(ch))
    sh.h('<div class="abs lg" style="left:%dpx;top:%dpx;font-size:%dpx;height:%dpx;color:%s;text-shadow:0 0 40px rgba(255,90,31,.5);line-height:%dpx">%s</div>' % (x0 + 36, y0 + 90, N, lh, HOT, lh, digs))
    sh.h('<div class="abs lg" style="left:%dpx;top:%dpx;font-size:96px;color:%s">%s</div>' % (x0 + 40, y0 + 100 + lh + 20, PAPER, esc(a["unit"])))
    # scan line sweeps the frame continuously
    sh.h('<div class="abs" id="%s-hs" style="left:%dpx;top:%dpx;width:%dpx;height:4px;background:%s;box-shadow:0 0 24px %s"></div>' % (sh.sid, x0, y0, x1 - x0, CYAN, CYAN))
    sh.js.append("rep('#%s-hs',%s,%s,'y:0;opacity:.9','y:%d;opacity:.9',1.3,'sine.inOut');" % (sh.sid, sh.t(0.2), f3(d - 0.2), y1 - y0))
    # side chips scroll up continuously
    chips = [a.get("label", ""), a["unit"], "ALL FIGURES ROUNDED", "SOURCES IN DESCRIPTION"] * 3
    sh.h('<div class="abs" style="left:1290px;top:140px;width:520px;height:660px;overflow:hidden"><div class="abs" id="%s-chs" style="left:0;top:0;width:520px">%s</div></div>' % (
        sh.sid, "".join('<div data-layout-allow-occlusion class="chip" style="position:relative;margin-bottom:26px;white-space:normal;border-color:%s">%s</div>' % (CYAN if k % 3 else HOT, esc(c)) for k, c in enumerate(chips))))
    sh.ft("#%s-chs" % sh.sid, 0, d, "y:620", "y:-520", "none")
    sh.dial(820, 470, 215, CYAN, 0.3, eq=False)
    sh.burst(x1 - 140, y0 + 300, 1.3 if d > 2 else d * 0.5)
    finish(sh, None, img)


def grid(sh):
    a, d = sh.args, sh.dur
    sh.bg(None)
    v, fmt, fin = numspec(a["num"])
    unit = a["unit"]
    if "HOMES" in unit:
        cols, rows, hl = 20, 10, 0
    elif "PERCENT" in unit:
        cols, rows, hl = 10, 10, 10
    else:
        cols, rows, hl = 15, 9, 0
    n = cols * rows
    cell = int(min(1100 / cols, 660 / rows))
    gx, gy = 110, 150
    cells = ""
    for r in range(rows):
        for c in range(cols):
            k = r * cols + c
            col = HOT if (hl and k < hl) else (AMBER if k == n - 1 else CYAN)
            cells += '<i class="gc%s" style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s;opacity:.9"></i><i style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;border:2px solid rgba(244,241,234,.18)"></i>' % (
                " gcl" if k == n - 1 else "", gx + c * cell, gy + r * cell, cell - 8, cell - 8, col, gx + c * cell, gy + r * cell, cell - 8, cell - 8)
    sh.h('<div class="abs" id="%s-g">%s</div>' % (sh.sid, cells))
    tot = min(d * 0.72, 3.0)
    sh.js.append("grid('#%s-g .gc',%s,%s);" % (sh.sid, sh.t(0.25), f3(tot)))
    sh.js.append("rep('#%s-g .gcl',%s,%s,'scale:1','scale:1.35',.35,'sine.inOut');" % (sh.sid, sh.t(0.25 + tot), f3(max(0.3, d - 0.25 - tot))))
    lbl(sh, a.get("label", ""), 1290, 180, 30, CYAN, 0.1, 520)
    sh.h('<div class="abs lg gnum" style="left:1280px;top:290px;font-size:%dpx;color:%s;text-shadow:0 0 40px rgba(255,90,31,.5)">0</div>' % (int(min(300, 520 / (0.42 * len(fin)))), HOT))
    sh.cnt(".gnum", 0, v, 0.25, tot, fmt, "power2.out")
    ul, up = fit_lines(unit, 520, 260, cap=84)
    sh.h('<div class="abs lg gun" style="left:1284px;top:560px;font-size:%dpx;line-height:.95;color:%s;width:540px">%s</div>' % (up, PAPER, "<br>".join(esc(x) for x in ul)))
    sh.ft(".gun", 0.4, 0.6, "clipPath:inset(0 100% 0 0)", "clipPath:inset(0 0% 0 0)", "power3.out")
    sh.ft(".gnum", 0.25 + tot, max(0.3, d - 0.25 - tot), "scale:1", "scale:1.08;transformOrigin:0% 50%", "sine.inOut")
    sh.burst(1560, 420, 0.25 + tot)
    finish(sh, None, None, "Each square is one share of the total, filled as the figure is spoken")


def compare(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.8, (1.0, 1.2, 0, 0, -40, 0)) if img else sh.bg(None)
    va, vb = float(a["a"]), float(a["b"])
    names = {("135", "31800"): ("99 AI DATA CENTER SITES", "ALL ELECTRICITY GENERATED, 2025"), ("2.6", "4.6"): ("RAW COMPUTE CAPACITY", "AGENT INFERENCE CAPACITY")}.get((a["a"], a["b"]), ("A", "B"))
    lbl(sh, a.get("label", ""), 110, 150, 32, CYAN, 0.1, 1700)
    W = 1700
    wa = max(14, int(W * va / vb))
    fa = "{:,}".format(int(va)) if va >= 100 else a["a"]
    fb = "{:,}".format(int(vb)) if vb >= 100 else a["b"]
    sh.h('<div class="abs mono" style="left:110px;top:240px;font-size:30px;font-weight:600;color:%s">%s</div>' % (HOT, names[0]))
    sh.h('<div class="abs" id="%s-ba" style="left:110px;top:285px;width:%dpx;height:130px;background:%s;box-shadow:0 0 40px rgba(255,90,31,.5)"></div>' % (sh.sid, wa, HOT))
    sh.ft("#%s-ba" % sh.sid, 0.3, 0.8, "x:-%d;scaleX:.2;transformOrigin:0%% 50%%" % (wa + 200), "x:0;scaleX:1", "expo.out")
    sh.h('<div class="abs lg" id="%s-va" style="left:%dpx;top:268px;font-size:170px;color:%s">0</div>' % (sh.sid, 110 + wa + 30, HOT))
    sh.js.append("cnt('#%s-va',0,%s,%s,1,'%s','power3.out');" % (sh.sid, va, sh.t(0.4), "c" if va >= 100 else "d1"))
    sh.h('<div class="abs mono" style="left:110px;top:470px;font-size:30px;font-weight:600;color:%s">%s</div>' % (CYAN, names[1]))
    sh.h('<div class="abs" id="%s-bb" style="left:110px;top:515px;width:%dpx;height:130px;background:linear-gradient(90deg,%s,#0a7a91);box-shadow:0 0 40px rgba(25,211,243,.4)"></div>' % (sh.sid, W, CYAN))
    sh.ft("#%s-bb" % sh.sid, 0.6, 1.0, "x:%d;scaleX:.2;transformOrigin:100%% 50%%" % (W + 200), "x:0;scaleX:1", "expo.out")
    sh.h('<div class="abs lg" id="%s-vb" style="left:110px;top:540px;width:%dpx;text-align:right;padding-right:30px;font-size:120px;color:%s;mix-blend-mode:normal">0</div>' % (sh.sid, W, INK))
    sh.js.append("cnt('#%s-vb',0,%s,%s,1.2,'%s','power3.out');" % (sh.sid, vb, sh.t(0.7), "c" if vb >= 100 else "d1"))
    sh.h('<i class="abs shm" style="left:110px;top:515px;width:160px;height:130px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.4),transparent);transform:skewX(-20deg)"></i>')
    sh.rep(".shm", 1.4, max(0.3, d - 1.4), "x:-200", "x:%d" % (W + 100), 1.1, "power1.inOut")
    ratio = vb / va
    big = "%.1f%%" % (100 * va / vb) if ratio > 20 else "%.1fX" % ratio
    sh.h('<div class="abs" id="%s-bd" style="left:1330px;top:640px;width:420px;height:210px;border:6px solid %s;background:rgba(11,15,20,.88);border-radius:24px"><div class="lg" style="font-size:150px;text-align:center;margin-top:34px;color:%s">%s</div></div>' % (sh.sid, AMBER, AMBER, big))
    sh.ft("#%s-bd" % sh.sid, 1.5, 0.5, "scale:0;rotation:-12", "scale:1;rotation:0", "back.out(2)")
    sh.ft("#%s-bd" % sh.sid, 2.0, max(0.3, d - 2.0), "rotation:0", "rotation:3", "sine.inOut")
    if ratio > 20:
        sh.h('<div class="abs" id="%s-mg" style="left:%dpx;top:420px;width:200px;height:200px;border:8px solid %s;border-radius:50%%;background:rgba(11,15,20,.7)"><div class="lg" style="font-size:80px;text-align:center;margin-top:50px;color:%s">%s</div></div>' % (sh.sid, 110 + wa - 40, PAPER, HOT, fa))
        sh.ft("#%s-mg" % sh.sid, 1.1, 0.5, "scale:0;y:60", "scale:1;y:0", "back.out(2)")
        sh.ft("#%s-mg" % sh.sid, 1.7, max(0.3, d - 1.7), "x:0", "x:60", "sine.inOut")
    finish(sh, None, img)


def bars(sh):
    a, d = sh.args, sh.dur
    ser = BARS[a["series"]]
    img = a.get("img")
    sh.bg(img, 0.84, (1.0, 1.2, 40, 0, -40, 0)) if img else sh.bg(None)
    rows = ser["rows"]
    mx = max(abs(v) for _, v in rows)
    pre, post = ser.get("pre", ""), ser.get("post", "")
    lbl(sh, a.get("label", ""), 110, 150, 34, CYAN, 0.1, 1100)
    rh = min(150, 600 // len(rows))
    barmax = 640
    sh.h('<div class="abs" id="%s-bc" style="left:110px;top:230px;width:1180px;height:%dpx;overflow:hidden">' % (sh.sid, rh * len(rows) + 40))
    for k, (nm, v) in enumerate(rows):
        y = k * rh
        w = max(14, int(barmax * abs(v) / mx))
        col = HOT if (k == 0 and len(rows) > 2) or (len(rows) <= 2 and k == len(rows) - 1) or v < 0 else CYAN
        isf = float(v) != int(v)
        fm = "d2" if min(abs(x) for _, x in rows) < 1 and isf else ("d1" if isf else "c")
        sh.h('<div class="abs mono" style="left:0;top:%dpx;font-size:26px;font-weight:600;color:%s;width:330px;white-space:normal;line-height:1.15">%s</div>' % (y + 20, PAPER, esc(nm)))
        sh.h('<div class="abs br%d" style="left:350px;top:%dpx;width:%dpx;height:%dpx;background:linear-gradient(90deg,%s,%s);box-shadow:0 0 30px %s66"></div>' % (k, y + 10, w, rh - 50, "#0a7a91" if col == CYAN else "#a52a00", col, col))
        sh.h('<div class="abs lg bv%d" style="left:%dpx;top:%dpx;font-size:%dpx;color:%s">0</div>' % (k, 350 + w + 24, y + 2, min(110, rh - 30), col))
        t0 = 0.3 + 0.35 * k
        sh.ft(".br%d" % k, t0, 1.0, "scaleX:0;transformOrigin:0% 50%", "scaleX:1", "expo.out")
        sh.js.append("cnt('%s',0,%s,%s,1,'%s','power3.out');" % (sh.q(".bv%d" % k), v, sh.t(t0), fm))
        sh.ft(".bv%d" % k, t0, 0.5, "x:-80;opacity:0", "x:0;opacity:1", "power3.out")
    sh.h('<i class="abs shm" style="left:0;top:0;width:140px;height:%dpx;background:linear-gradient(90deg,transparent,rgba(255,255,255,.28),transparent);transform:skewX(-20deg)"></i></div>' % (rh * len(rows) + 40))
    sh.rep(".shm", 1.2, max(0.3, d - 1.2), "x:-200", "x:1300", 1.0, "power1.inOut")
    # right: callout card over a dial
    sh.dial(1570, 470, 230, CYAN, 0.25)
    big, small = ser["call"]
    sh.h('<div class="abs lg" id="%s-cb" style="left:1330px;top:360px;width:480px;text-align:center;font-size:%dpx;color:%s;text-shadow:0 0 40px rgba(255,90,31,.6)">%s</div>' % (sh.sid, int(min(190, 460 / (0.42 * len(big)))), HOT, esc(big)))
    sh.h('<div class="abs mono" id="%s-cs" style="left:1330px;top:%dpx;width:480px;text-align:center;font-size:26px;font-weight:600;color:%s;white-space:normal;line-height:1.2">%s</div>' % (sh.sid, 360 + int(min(190, 460 / (0.42 * len(big))) * 0.95) + 10, PAPER, esc(small)))
    tc = 0.3 + 0.35 * len(rows) + 0.6
    sh.ft("#%s-cb" % sh.sid, tc, 0.5, "scale:2;opacity:0;filter:blur(14px)", "scale:1;opacity:1;filter:blur(0px)", "expo.out")
    sh.ft("#%s-cb" % sh.sid, tc + 0.5, max(0.3, d - tc - 0.5), "scale:1", "scale:1.07", "sine.inOut")
    sh.ft("#%s-cs" % sh.sid, tc + 0.1, 0.5, "opacity:0;y:20", "opacity:1;y:0", "power3.out")
    sh.burst(1570, 470, tc)
    finish(sh, None, img, "Source: " + ser["src"])


def rank(sh):
    a, d = sh.args, sh.dur
    sh.bg(None)
    lbl(sh, a.get("label", ""), 110, 120, 32, CYAN, 0.1, 1100)
    mx = TOP10[0][1]
    rh = 66
    perm = [3, 7, 0, 9, 5, 2, 8, 1, 6, 4]
    sh.h('<div class="abs" style="left:0;top:0;width:1920px;height:1080px">')
    for k, (nm, v) in enumerate(TOP10):
        y0 = 180 + perm[k] * rh
        y1 = 180 + k * rh
        w = int(560 * v / mx)
        sh.h('<div class="abs rw%d" style="left:110px;top:%dpx;width:1200px;height:%dpx">' % (k, y1, rh - 8))
        sh.h('<div class="abs mono" style="left:0;top:14px;width:480px;font-size:24px;font-weight:600;color:%s;white-space:nowrap">%02d %s</div>' % (PAPER, k + 1, esc(nm[:30])))
        sh.h('<div class="abs rb%d" style="left:500px;top:6px;width:%dpx;height:%dpx;background:linear-gradient(90deg,#0a7a91,%s)"></div>' % (k, w, rh - 20, HOT if k == 0 else CYAN))
        sh.h('<div class="abs lg rv%d" style="left:%dpx;top:2px;font-size:52px;color:%s">0</div>' % (k, 500 + w + 16, HOT if k == 0 else PAPER))
        sh.h('</div>')
        sh.ft(".rw%d" % k, 0, 0.9, "y:%d;opacity:0" % (y0 - y1), "y:%d;opacity:1" % (y0 - y1), "power3.out")
        sh.ft(".rw%d" % k, 0.9 + 0.04 * k, 1.1, "y:%d" % (y0 - y1), "y:0", "power3.inOut")
        sh.ft(".rb%d" % k, 0.1, 1.9, "scaleX:0;transformOrigin:0% 50%", "scaleX:1", "expo.out")
        sh.js.append("cnt('%s',0,%s,%s,1.9,'c','power3.out');" % (sh.q(".rv%d" % k), v, sh.t(0.1)))
    sh.h('</div>')
    sh.h('<i class="abs shm" style="left:0;top:180px;width:140px;height:700px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.22),transparent);transform:skewX(-20deg)"></i>')
    sh.rep(".shm", 1.5, max(0.3, d - 1.5), "x:100", "x:1300", 1.2, "power1.inOut")
    sh.h('<div class="abs" id="%s-tt" style="left:1400px;top:200px;width:410px;height:560px;border:4px solid %s;background:rgba(11,15,20,.85)"><div class="mono" style="font-size:26px;font-weight:600;color:%s;margin:30px 0 0 30px">TOTAL, 99 SITES</div><div class="lg" style="font-size:240px;color:%s;text-align:center;margin-top:50px">%s</div><div class="mono" style="font-size:26px;text-align:center;color:%s;margin-top:10px">TOP 10 SHOWN</div></div>' % (sh.sid, HOT, CYAN, HOT, esc(a.get("total", "")), PAPER))
    sh.ft("#%s-tt" % sh.sid, 1.2, 0.6, "scale:.4;opacity:0;rotation:-8", "scale:1;opacity:1;rotation:0", "back.out(1.8)")
    sh.ft("#%s-tt" % sh.sid, 1.9, max(0.3, d - 1.9), "scale:1", "scale:1.04", "sine.inOut")
    sh.burst(1605, 480, 1.3)
    finish(sh, None, None, "Source: Epoch AI, data_centers.csv (CC BY)")


# ------------------------------------------------------------------------------------------- line chart
def line(sh):
    a, d = sh.args, sh.dur
    ser = LINES[a["series"]]
    img = a.get("img")
    sh.bg(img, 0.86, (1.0, 1.18, 30, 0, -30, 0)) if img else sh.bg(None)
    X0, X1, Y0, Y1 = 170, 1770, 250, 780
    ys = ser["y"]
    pts = []
    ns = 90
    for k in range(ns):
        u = k / (ns - 1) * (len(ys) - 1)
        i = min(int(u), len(ys) - 2)
        f = u - i
        f2 = (1 - math.cos(f * math.pi)) / 2
        yv = ys[i] * (1 - f2) + ys[i + 1] * f2
        pts.append((X0 + (X1 - X0) * k / (ns - 1), Y1 - (Y1 - Y0) * yv))
    L = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) for k in range(ns - 1))
    path = "M" + " L".join("%.1f %.1f" % p for p in pts)
    area = path + " L%d %d L%d %d Z" % (X1, Y1, X0, Y1)
    lbl(sh, a.get("label", ""), 110, 150, 34, CYAN, 0.1, 1600)
    svg = ['<svg class="abs" id="%s-sv" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">' % sh.sid]
    svg.append('<defs><linearGradient id="%s-gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s" stop-opacity=".55"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient></defs>' % (sh.sid, HOT, HOT))
    for k in range(6):
        y = Y0 + (Y1 - Y0) * k / 5
        svg.append('<line class="gl" x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-opacity=".25" stroke-width="2" stroke-dasharray="14 14"/>' % (X0, y, X1, y, PAPER))
    for k in range(7):
        x = X0 + (X1 - X0) * k / 6
        svg.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-opacity=".12" stroke-width="2"/>' % (x, Y0, x, Y1, PAPER))
    svg.append('<path id="%s-ar" d="%s" fill="url(#%s-gr)"/>' % (sh.sid, area, sh.sid))
    svg.append('<path d="%s" fill="none" stroke="%s" stroke-width="4" stroke-dasharray="3 14" stroke-linecap="round" stroke-opacity=".35"/>' % (path, PAPER))
    svg.append('<path id="%s-ln" d="%s" fill="none" stroke="%s" stroke-width="12" stroke-linejoin="round" stroke-linecap="round" stroke-opacity=".25"/>' % (sh.sid, path, HOT))
    svg.append('<path id="%s-ln2" d="%s" fill="none" stroke="%s" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>' % (sh.sid, path, AMBER))
    svg.append('<circle id="%s-hd" cx="%d" cy="%d" r="14" fill="%s" stroke="%s" stroke-width="5"/>' % (sh.sid, X0, Y1, PAPER, HOT))
    svg.append('</svg>')
    sh.h("".join(svg))
    td = min(d * 0.78, 3.6)
    sh.js.append("trace('#%s-ln,#%s-ln2','#%s-hd',%s,%.1f,%s,%s,'sine.out');" % (sh.sid, sh.sid, sh.sid, json.dumps([[round(x, 1), round(y, 1)] for x, y in pts]), L, sh.t(0.3), f3(td)))
    sh.ft("#%s-ar" % sh.sid, 0.3, td, "clipPath:inset(0 100% 0 0)", "clipPath:inset(0 0% 0 0)", "sine.out")
    sh.rep(".gl", 0, d, "strokeDashoffset:0", "strokeDashoffset:-56", 1.0, "none")
    # axis labels
    sh.h('<div class="abs mono" style="left:%dpx;top:%dpx;width:40px;text-align:right;font-size:24px;color:%s">%s</div>' % (X0 - 50, Y1 - 16, PAPER, esc(ser["ylab"][0])))
    sh.h('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:24px;color:%s">%s</div>' % (X0, Y0 - 38, PAPER, esc(ser["ylab"][1])))
    nx = len(ser["x"])
    for k, xl in enumerate(ser["x"]):
        al = "left" if k == 0 else ("right" if k == nx - 1 else "center")
        lx = X0 if k == 0 else (X1 - 300 if k == nx - 1 else X0 + (X1 - X0) * k / (nx - 1) - 150)
        sh.h('<div class="abs mono" style="left:%dpx;top:%dpx;font-size:24px;color:%s;width:300px;text-align:%s;transform:translateX(%dpx)">%s</div>' % (lx, Y1 + 14, PAPER, al, 0 if k == 0 else 0, esc(xl)))
    # callouts: left top card (fills the empty upper left), end label near the head
    big = a.get("total") or ser["end"]
    sh.h('<div class="abs" id="%s-cc" style="left:%dpx;top:%dpx;width:640px"><div class="lg" style="font-size:%dpx;color:%s;text-shadow:0 0 40px rgba(255,90,31,.6)">%s</div><div class="mono" style="font-size:26px;font-weight:600;color:%s;white-space:normal;line-height:1.25">%s</div></div>' % (sh.sid, 230, 290, int(min(250, 600 / (0.42 * len(big)))), HOT, esc(big), PAPER, esc(ser["call"])))
    tc = 0.3 + td * 0.55
    sh.ft("#%s-cc" % sh.sid, tc, 0.5, "scale:.6;opacity:0;x:-40", "scale:1;opacity:1;x:0;transformOrigin:0% 0%", "back.out(1.8)")
    sh.ft("#%s-cc" % sh.sid, tc + 0.5, max(0.3, d - tc - 0.5), "scale:1", "scale:1.06", "sine.inOut")
    sh.h('<div class="abs lg" id="%s-el" style="left:1380px;top:%dpx;width:360px;text-align:right;font-size:70px;color:%s">%s</div>' % (sh.sid, 190, AMBER, esc(ser["end"])))
    sh.ft("#%s-el" % sh.sid, 0.3 + td, 0.5, "opacity:0;y:20", "opacity:1;y:0", "power3.out")
    sh.h('<div class="abs mono" style="left:110px;top:828px;font-size:22px;color:%s;opacity:.8">%s</div>' % (AMBER, esc(ser["note"])))
    sh.rep("#%s-hd" % sh.sid, 0.3 + td, max(0.3, d - 0.3 - td), "scale:1;transformOrigin:50% 50%", "scale:1.9;transformOrigin:50% 50%", 0.5, "sine.inOut")
    sh.burst(X1, int(pts[-1][1]), 0.3 + td, AMBER)
    finish(sh, None, img, "Source: " + ser["src"])


# ------------------------------------------------------------------------------------------- type, wall, ticker
def type_(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.62, (1.0, 1.26, -60 if sh.i % 2 else 60, 10, 60 if sh.i % 2 else -60, -20))
    txt = a["text"]
    for k, (y, dr) in enumerate([(120, -1), (700, 1)]):
        sh.h('<div class="abs lg" id="%s-mq%d" style="left:0;top:%dpx;font-size:230px;color:transparent;-webkit-text-stroke:3px %s;opacity:.16">%s</div>' % (sh.sid, k, y, PAPER if k else CYAN, esc((txt + "   ") * 6)))
        sh.ft("#%s-mq%d" % (sh.sid, k), 0, d, "x:%d" % (0 if dr < 0 else -1800), "x:%d" % (-1800 if dr < 0 else 0), "none")
    px, times = sh.headline(txt, 130, 170, 1660, 600, cap=380, align="center")
    sh.flash(times[0])
    sh.h('<div class="abs" id="%s-ru" style="left:560px;top:800px;width:800px;height:8px;background:%s"></div>' % (sh.sid, HOT))
    sh.ft("#%s-ru" % sh.sid, 0.3, 0.6, "scaleX:0", "scaleX:1", "expo.out")
    sh.ft("#%s-ru" % sh.sid, 0.9, max(0.3, d - 0.9), "width:800;x:0", "width:800;x:%d" % (160 if sh.i % 2 else -160), "none")
    finish(sh, a.get("kicker"), img)


def wall(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.78, (1.0, 1.2, 0, 0, 0, 0))
    words = a["text"]
    rows, rhh = 4, 190
    lit = sh.i % rows
    for k in range(rows):
        dr = 1 if k % 2 else -1
        y = 120 + k * (rhh + 18)
        content = esc((words + "  /  ") * 5)
        sh.h('<div class="abs wr%d" style="left:0;top:%dpx;width:1920px;height:%dpx"><div class="abs lg wg%d" style="left:0;top:0;font-size:%dpx;color:transparent;-webkit-text-stroke:3px %s">%s</div><div class="abs lg wf%d" style="left:0;top:0;font-size:%dpx;color:%s;opacity:0">%s</div></div>' % (k, y, rhh, k, rhh, CYAN if k % 2 else PAPER, content, k, rhh, HOT, content))
        sh.ft(".wr%d" % k, 0, d, "x:%d" % (0 if dr < 0 else -1600), "x:%d" % (-1600 if dr < 0 else 0), "none")
    for k, t in enumerate([0.5, d * 0.5, d * 0.8]):
        if t > d - 0.3:
            continue
        for r in range(rows):
            off = 36 * (1 if (r + k) % 2 else -1)
            sh.ft(".wg%d" % r, t, 0.05, "x:0", "x:%d" % off, "none")
            sh.ft(".wg%d" % r, t + 0.05, 0.05, "x:%d" % off, "x:%d" % (-off // 2), "none")
            sh.ft(".wg%d" % r, t + 0.1, 0.06, "x:%d" % (-off // 2), "x:0", "none")
    t_lit = min(sh.vt(2)[1], d * 0.55)
    sh.ft(".wf%d" % lit, t_lit, 0.12, "opacity:0", "opacity:1", "none")
    sh.ft(".wf%d" % lit, t_lit + 0.12, 0.3, "scale:1.0", "scale:1.0", "none")
    sh.flash(t_lit)
    finish(sh, a.get("kicker"), img)


def ticker(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.78, (1.0, 1.22, 60, 0, -60, 0))
    names = [x.strip() for x in a["text"].split(",")]
    lbl(sh, a.get("label", ""), 110, 150, 34, CYAN, 0.1, 1700)
    for r, (y, size, dr, stroke) in enumerate([(240, 280, -1, False), (560, 170, 1, True)]):
        spans = ""
        for rep in range(4):
            for k, nm in enumerate(names):
                spans += '<span class="nm nm%d" style="color:%s;%s">%s</span><span style="color:%s"> / </span>' % (
                    k, "transparent" if stroke else PAPER, "-webkit-text-stroke:3px %s;" % PAPER if stroke else "", esc(nm), HOT)
        sh.h('<div class="abs lg tk%d" style="left:0;top:%dpx;font-size:%dpx">%s</div>' % (r, y, size, spans))
        sh.ft(".tk%d" % r, 0, d, "x:%d" % (0 if dr < 0 else -2600), "x:%d" % (-2600 if dr < 0 else 0), "none")
    ts = sh.vt(len(names), lo=0.3)
    for k, t in enumerate(ts):
        sh.ft(".tk0 .nm%d" % k, t, 0.12, "color:#F4F1EA;scale:1", "color:#FF5A1F;scale:1.0", "none")
        sh.ft(".tk0 .nm%d" % k, t + 0.5, 0.2, "color:#FF5A1F", "color:#F4F1EA", "none")
    sh.flash(ts[0])
    finish(sh, None, img)


def diagram(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.84, (1.0, 1.2, 50, 0, -50, 0))
    nodes = a["nodes"].split(",")
    n = len(nodes)
    bw, gap = 340, (1700 - 340 * n) // (n - 1)
    sh.headline(a.get("text", ""), 110, 130, 1700, 150, cap=170, align="left", drift=False)
    ts = sh.vt(n, lo=0.5, hi=d - 1.0)
    cy = 480
    for k, nm in enumerate(nodes):
        x = 110 + k * (bw + gap)
        sh.h('<div class="abs dn%d" style="left:%dpx;top:%dpx;width:%dpx;height:220px;border:5px solid %s;background:rgba(11,15,20,.88);border-radius:20px;text-align:center"><div class="lg" style="font-size:70px;color:%s;margin-top:18px">0%d</div><div class="lg" style="font-size:%dpx;color:%s;margin-top:6px;line-height:.95">%s</div></div>' % (
            k, x, cy - 110, bw, HOT if k == n - 1 else CYAN, HOT, k + 1, 66 if len(nm) < 11 else 52, PAPER, esc(nm)))
        t0 = ts[k] if k else 0.3
        sh.ft(".dn%d" % k, t0, 0.5, "scale:.2;opacity:0;y:60", "scale:1;opacity:1;y:0", "back.out(2)")
        sh.ft(".dn%d" % k, t0 + 0.5, max(0.3, d - t0 - 0.5), "y:0", "y:%d" % (-14 if k % 2 else 14), "sine.inOut")
        if k < n - 1:
            lx = x + bw
            sh.h('<div class="abs ln%d" style="left:%dpx;top:%dpx;width:%dpx;height:8px;background:%s"></div>' % (k, lx, cy - 4, gap, CYAN))
            sh.ft(".ln%d" % k, ts[k + 1] - 0.2, 0.4, "scaleX:0;transformOrigin:0% 50%", "scaleX:1", "power3.out")
            sh.h('<i class="abs pl%d" style="left:%dpx;top:%dpx;width:26px;height:26px;border-radius:50%%;background:%s;box-shadow:0 0 24px %s"></i>' % (k, lx, cy - 13, HOT, HOT))
            sh.rep(".pl%d" % k, ts[k + 1], max(0.3, d - ts[k + 1]), "x:0;opacity:1", "x:%d;opacity:1" % (gap - 26), 0.55, "power1.inOut")
    sh.h('<div class="abs mono" id="%s-cv" style="left:0;top:700px;font-size:90px;color:%s;opacity:.3">%s</div>' % (sh.sid, CYAN, ">>> " * 40))
    sh.ft("#%s-cv" % sh.sid, 0, d, "x:-300", "x:200", "none")
    sh.flash(ts[-1])
    finish(sh, None, img)


def timeline(sh):
    a, d = sh.args, sh.dur
    sh.bg(a.get("img"), 0.84, (1.0, 1.2, 40, 0, -40, 0))
    sh.h('<div class="abs" id="%s-tg" style="left:0;top:0;width:2200px;height:1080px">' % sh.sid)
    sh.h('<div class="abs" style="left:150px;top:466px;width:1700px;height:8px;background:%s"></div>' % PAPER)
    for k, yr in enumerate(range(2026, 2032)):
        x = 200 + k * 300
        sh.h('<div class="abs" style="left:%dpx;top:446px;width:4px;height:48px;background:%s"></div><div class="abs lg" style="left:%dpx;top:500px;font-size:70px;color:%s">%d</div>' % (x, CYAN, x - 60, CYAN, yr))
    # pins: 2027 (Micron, above) and 2030 (SK Hynix, below)
    for (x, yr, txt, up, col) in [(500, 2027, a["text"], True, HOT), (1400, 2030, a.get("kicker", ""), False, AMBER)]:
        cardy = 190 if up else 600
        sh.h('<div class="abs pin%d" style="left:%dpx;top:%dpx;width:6px;height:%dpx;background:%s"></div>' % (yr, x - 3, 470 if not up else 330, 130 if not up else 140, col))
        sh.h('<div class="abs card%d" style="left:%dpx;top:%dpx;width:700px;padding:22px 30px;border:5px solid %s;background:rgba(11,15,20,.9);border-radius:16px"><div class="lg" style="font-size:96px;color:%s;line-height:.95">%s</div></div>' % (yr, x - 350 if up else x - 560, cardy if up else cardy + 100, col, col, esc(txt)))
    sh.h('<div class="abs" id="%s-ph" style="left:200px;top:340px;width:6px;height:260px;background:%s;box-shadow:0 0 30px %s"></div></div>' % (sh.sid, HOT, HOT))
    sh.ft("#%s-tg" % sh.sid, 0, d, "x:0", "x:-110", "none")
    sh.ft("#%s-ph" % sh.sid, 0.2, d * 0.85, "x:0", "x:1500", "power1.inOut")
    for yr, xx in [(2027, 300), (2030, 1200)]:
        tt = 0.2 + d * 0.85 * (xx / 1500.0) ** 0.8
        sh.ft(".card%d" % yr, tt, 0.5, "scale:0;opacity:0", "scale:1;opacity:1", "back.out(1.8)")
        sh.ft(".pin%d" % yr, tt, 0.3, "scaleY:0;transformOrigin:50% 100%", "scaleY:1", "power3.out")
        sh.ft(".card%d" % yr, tt + 0.5, max(0.3, d - tt - 0.5), "y:0", "y:-12", "sine.inOut")
    lbl(sh, "MEMORY SHORTAGE, HOW LONG", 110, 150, 32, CYAN, 0.1, 1600)
    finish(sh, None, a.get("img"))


# ------------------------------------------------------------------------------------------- chapter, title, end, credits
def chapter(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.72, (1.32, 1.04, 0, 0, 0, 0))
    for k in range(7):
        sh.h('<div class="abs" id="%s-hl%d" style="left:%dpx;top:%dpx;width:%dpx;height:4px;background:%s;opacity:.5"></div>' % (sh.sid, k, -200, 150 + k * 120, 900 + k * 120, PAPER if k % 2 else HOT))
        sh.ft("#%s-hl%d" % (sh.sid, k), 0.1, d, "x:%d" % (-300 if k % 2 else 900), "x:%d" % (1300 if k % 2 else -600), "none")
    lbl(sh, "CHAPTER", 110, 70, 36, CYAN, 0.1, 400)
    sh.h('<div class="abs lg" id="%s-nm" style="left:90px;top:130px;font-size:760px;color:%s;line-height:.85;text-shadow:0 0 60px rgba(255,90,31,.45)">%s</div>' % (sh.sid, HOT, esc(a["num"])))
    sh.ft("#%s-nm" % sh.sid, 0.05, 0.7, "clipPath:inset(0 100% 0 0);x:-120", "clipPath:inset(0 0% 0 0);x:0", "expo.out")
    sh.ft("#%s-nm" % sh.sid, 0.75, max(0.3, d - 0.75), "scale:1", "scale:1.08;transformOrigin:0% 50%", "none")
    sh.h('<div class="abs" id="%s-rl" style="left:960px;top:330px;width:850px;height:8px;background:%s"></div>' % (sh.sid, PAPER))
    sh.ft("#%s-rl" % sh.sid, 0.3, 0.6, "scaleX:0;transformOrigin:0% 50%", "scaleX:1", "expo.out")
    sh.headline(a["title"], 960, 380, 870, 420, cap=300, at=0.45)
    sh.burst(1000, 330, 0.45)
    finish(sh, None, img)


def title(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.6, (1.0, 1.34, 0, 0, -120, -20))
    lines = ["THE HUNGRY", "MACHINE"] if a["text"] == "THE HUNGRY MACHINE" else a["text"].split(" ", 1)
    for li, ln in enumerate(lines):
        sh.h('<div class="abs lg tl%d" style="left:0;top:%dpx;width:1920px;text-align:center;font-size:360px;color:%s;text-shadow:0 10px 60px rgba(0,0,0,.6)">%s</div>' % (li, 170 + li * 330, HOT if li else PAPER, chars(ln, "tc%d" % li)))
        sh.ft(".tc%d" % li, 0.2 + li * 0.4, 0.45, "opacity:0;y:%d;rotation:%d;scale:1.6" % (90, -8), "opacity:1;y:0;rotation:0;scale:1", "back.out(1.7)", "stagger:.05")
        sh.ft(".tl%d" % li, 1.2, max(0.3, d - 1.2), "scale:1", "scale:1.05", "none")
    sh.h('<i class="abs" id="%s-sw" style="left:0;top:0;width:260px;height:1080px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.5),transparent);transform:skewX(-18deg)"></i>' % sh.sid)
    sh.ft("#%s-sw" % sh.sid, 1.0, 1.4, "x:-400", "x:2200", "power2.inOut")
    sh.flash(0.2)
    sh.burst(960, 540, 1.0)
    finish(sh, a.get("kicker"), img)


def end(sh):
    a, d = sh.args, sh.dur
    img = a.get("img")
    sh.bg(img, 0.7, (1.3, 1.0, 0, 0, 0, 0))
    sh.h('<div class="abs lg" id="%s-en" style="left:0;top:300px;width:1920px;text-align:center;font-size:250px;color:%s">%s</div>' % (sh.sid, PAPER, chars(a["text"], "ec")))
    sh.ft(".ec", 0.2, 0.4, "opacity:0;y:60;scale:1.4", "opacity:1;y:0;scale:1", "back.out(1.6)", "stagger:.04")
    sh.ft("#%s-en" % sh.sid, 1.0, max(0.3, d - 1.0), "scale:1", "scale:.94", "none")
    sh.h('<div class="abs" id="%s-eu" style="left:460px;top:600px;width:1000px;height:8px;background:%s"></div>' % (sh.sid, HOT))
    sh.ft("#%s-eu" % sh.sid, 0.6, 0.7, "scaleX:0", "scaleX:1", "expo.out")
    sh.h('<div class="abs mono" id="%s-es" style="left:0;top:660px;width:1920px;text-align:center;font-size:44px;font-weight:600;letter-spacing:.14em;color:%s">%s</div>' % (sh.sid, CYAN, esc(a.get("kicker", ""))))
    sh.ft("#%s-es" % sh.sid, 1.0, 0.6, "opacity:0;y:30;letterSpacing:.4em", "opacity:1;y:0;letterSpacing:.14em", "power3.out")
    finish(sh, None, img)


def credits(sh):
    a, d = sh.args, sh.dur
    sh.bg(None)
    ids = [i for i in MAN]
    cols = ""
    for c in range(4):
        sel = ids[c * 10:(c + 1) * 10 + 1][:10]
        cols += '<div class="abs mc%d" style="left:%dpx;top:0;width:470px">%s</div>' % (c, c * 480, "".join('<img class="ph" style="position:relative;display:block;width:470px;height:300px;margin-bottom:10px" src="%s" alt="">' % img_src(i) for i in sel))
        sh.ft(".mc%d" % c, 0, d, "y:%d" % (-100 if c % 2 else -1900), "y:%d" % (-1900 if c % 2 else -100), "none")
    sh.h(cols)
    sh.h('<div class="scrim" style="background:rgba(11,15,20,.86)"></div>')
    sh.h('<div class="abs lg" style="left:110px;top:140px;font-size:130px;color:%s">%s</div>' % (HOT, chars(a["text"], "cc")))
    sh.ft(".cc", 0.1, 0.3, "opacity:0;y:40", "opacity:1;y:0", "power3.out", "stagger:.02")
    lines = []
    for i in ids:
        m = MAN[i]
        au = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.get("author", "") or "")).strip()[:30]
        lines.append("%s: %s, %s" % (i, au, m["license"]))
    half = (len(lines) + 1) // 2
    for c, chunk in enumerate([lines[:half], lines[half:]]):
        sh.h('<div class="abs" style="left:%dpx;top:310px;width:850px;height:540px;overflow:hidden"><div class="abs mono crl%d" style="left:0;top:0;font-size:23px;line-height:36px;color:%s">%s</div></div>' % (110 + c * 880, c, PAPER, "<br>".join(esc(x) for x in chunk)))
        sh.ft(".crl%d" % c, 0.2, d - 0.2, "y:540", "y:-%d" % (len(chunk) * 36 - 100), "none")
    finish(sh, None, None, "Sources and full credits are in the description")


RECIPES = dict(zoom_crop=zoom_crop, photo_push=photo_push, photo_pan=photo_pan, photo_mask=photo_mask, photo_split=photo_split,
               big_num=big_num, counter_hud=counter_hud, type=type_, wall=wall, bars=bars, line=line, rank=rank, grid=grid,
               compare=compare, diagram=diagram, ticker=ticker, timeline=timeline, chapter=chapter, title=title, end=end, credits=credits)
