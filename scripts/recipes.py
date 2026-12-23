#!/usr/bin/env python3
"""Documentary shot recipes (v4). Each takes a comp_lib.Shot and emits HTML + GSAP calls.
Marker syntax in SCRIPT.md: [S recipe|key:value|...].

Text systems (STYLE_ANALYSIS_V4 section 3), mixed on purpose:
  S1 hard-swap narration caption (comp_lib.captions)      S5 glow counter, digits appended every 10 frames  (stat sty:glow)
  S2 hero keyword, 62 px lead + 165 px keyword (stat sty:hero)  S6 lower third at x=104 y=810 (footage, photo with name)
  S3 line card, Inter 600 90 px, whole line in one frame (linecard)  S7 fade-and-scale oblique numerals (stat sty:oblique, date)
  S4 typewriter on a pale card with a caret (typed)       S8 hero word over a defocused plate (stat sty:defocus, hero)
  stacked caps block with a serif italic word (blocks); annotations: circle (doc), marker (doc), arrow (bars), underline (linecard)
Text over a clip or photo lives in a separate overlay element (Shot.over) that outlives the first picture, so the picture
can cut underneath it (the `cut` pieces planned in shots.py). Colours only from palette.py."""
import re
from comp_lib import *
import comp_lib
from palette import INK, PAPER, ACCENT, STONE, ALERT, PARCHMENT, CAPTION, WHITE, PALEPAPER, NAVY, rgba

TOKENS.update({"__NAVY__": NAVY})
add_css("""
.hl{position:relative;display:inline-block}.hl>b{position:relative;font-weight:inherit}
.hl>i{position:absolute;left:-8px;right:-8px;top:52%;bottom:4%;background:__ACCENT__;opacity:.45;mix-blend-mode:multiply;transform-origin:0 50%}
.hl>svg{position:absolute;left:-26px;top:-20px;width:calc(100% + 52px);height:calc(100% + 40px);overflow:visible}
.card{position:absolute;background:__PARCH__;color:__INK__;border-radius:10px;box-shadow:0 24px 60px rgba(0,0,0,.45)}
.card .tg{font-family:'Poppins',sans-serif;font-weight:500;font-size:30px;font-weight:600;letter-spacing:.14em;color:__ALERTINK__;text-transform:uppercase}
.card .sr{font-family:'Inter',sans-serif;font-weight:500;font-size:28px;color:__INK62__}
.hd{position:absolute;width:12px;height:12px;background:__ACCENT__;opacity:0}
.dot{position:absolute;border-radius:50%;background:__PAPER__}
.col{position:absolute;transform-origin:50% 100%}
.o0{opacity:0}
.lead{font-family:'Inter',sans-serif;font-weight:400;font-size:62px;line-height:1.1;letter-spacing:-.02em;color:__CAP__;text-shadow:0 2px 24px __INKS__}
.key{font-family:'Inter',sans-serif;font-weight:500;font-size:165px;line-height:.85;letter-spacing:-.045em;color:__CAP__;white-space:pre;text-shadow:0 2px 30px __INKS__}
.glow{font-family:'Poppins',sans-serif;font-weight:500;font-size:128px;line-height:1;color:__CAP__;white-space:pre;text-shadow:0 0 18px rgba(255,255,255,.55),0 0 4px #fff}
.obq{font-family:'Inter',sans-serif;font-weight:800;font-style:oblique 10deg;line-height:.8;letter-spacing:-.04em;color:__CAP__;white-space:pre;transform-origin:0 60%}
.hw{font-family:'Oswald',sans-serif;font-weight:700;font-size:160px;line-height:1;letter-spacing:-.01em;color:__CAP__;text-transform:uppercase;white-space:nowrap;text-shadow:0 2px 30px __INKS__}
.aside{font-family:'Playfair Display',serif;font-weight:600;font-size:68px;text-shadow:0 2px 24px __INKS__;line-height:1;color:__CAP__;text-transform:lowercase;white-space:nowrap}
.ln{font-family:'Inter',sans-serif;font-weight:600;font-size:90px;line-height:1.12;letter-spacing:-.04em}
.mono{font-family:'JetBrains Mono',monospace;font-weight:500;font-size:38px;line-height:1.5;color:__NAVY__}
.mono .ch{position:relative;opacity:0}.mono .cr{position:absolute;right:-4px;top:4px;width:3px;height:38px;background:__NAVY__;opacity:0}
""")
TOP = 60
DIM = {"stat": .5, "date": .55, "doc": .66, "quote": .55, "split": .6, "swap": .6, "hero": .45}


def pretty(t):
    return re.sub(r"[A-Z]{3,}", lambda m: m.group(0).lower(), t)


def media_of(sh, key="bg", default_move="in", **kw):
    a = sh.args
    sh.media(a[key], ss=float(a.get("ss", 0)), move=a.get("dir", default_move), fx=float(a.get("fx", 50)), fy=float(a.get("fy", 50)), zoom=float(a.get("zoom", 0)), **kw)


def footage(sh):
    a = sh.args
    sh.media(a["clip"], ss=float(a.get("ss", 0)), move=a.get("dir", a.get("push", "in")), fx=float(a.get("fx", 50)), fy=float(a.get("fy", 50)), zoom=float(a.get("zoom", 0)))
    sh.lower_third()


def photo(sh):
    a = sh.args
    sh.media(a["img"], move=a.get("dir", "in"), fx=float(a.get("fx", 50)), fy=float(a.get("fy", 50)), zoom=float(a.get("zoom", 0)))
    sh.lower_third()


def cut(sh):
    """A new picture under a text card that is still on screen (the text lives in the lead shot's overlay)."""
    media_of(sh)
    sh.dim(float(sh.args.get("dim", .5)))


def blur_in(sh, frames=12):
    sel = ("#mw-" + sh.sid) if sh.vid else sh.q(".mw")
    sh.js.append("ft('%s',%s,%s,'filter:blur(14px)','filter:blur(0px)','power2.out','');" % (sel, sh.t(0), f3(frames * F)))


def stat(sh):
    """Number card over a darkened clip or photo, four text systems chosen with sty: hero, glow, defocus, oblique.
    args: bg, num, prefix, suffix, kicker, src, fmt (i, c), sty."""
    a = sh.args
    media_of(sh)
    sh.dim(DIM["stat"])
    num = int(float(a["num"]))
    pre, suf = a.get("prefix", ""), a.get("suffix", "")
    fmt = "c" if a.get("fmt") == "c" else "i"
    body = f"{num:,}" if fmt == "c" else str(num)
    sty = a.get("sty", "hero")
    kick = a.get("kicker", "")
    if sty == "defocus":
        blur_in(sh)
    with sh.over():
        if sty == "glow":       # S5: digits appended one at a time, soft white glow
            final = pre + body + suf
            n = len(final)
            step = min(10 * F, max((sh.dur - 0.5) / n, 2 * F))
            size = 128 if n <= 11 else 112
            sh.h('<div class="c" style="top:300px"><div class="glow" style="font-size:%dpx">%s</div></div>' % (size, "".join('<span class="ch o0">%s</span>' % esc(c) for c in final)))
            sh.h('<div class="c kick kk o0" style="top:%dpx">%s</div>' % (300 + size + 36, esc(kick)))
            for i in range(n):
                sh.st(".ch:nth-child(%d)" % (i + 1), 0.06 + i * step, "opacity:1")
            sh.st(".kk", 0.06 + min(n * step, sh.dur - 0.2), "opacity:1")
        elif sty == "oblique":   # S7: numerals fade up from grey while scaling 1.6 to 1.0
            final = pre + body + suf
            size = int(min(330, 1500 / (0.62 * len(final))))
            sh.h('<div class="abs" style="left:190px;top:230px"><div class="lead ld o0" style="font-size:75px;font-weight:600">%s</div>'
                 '<div class="obq ob" style="font-size:%dpx;margin-top:16px">%s</div></div>' % (esc(pretty(kick).lower()), size, esc(pretty(final))))
            sh.st(".ld", 0, "opacity:1")
            sh.ft(".ob", 0, 7 * F, "opacity:.1;color:#8A93A0", "opacity:1;color:%s" % CAPTION, "power3.out")
            sh.ft(".ob", 0, 10 * F, "scale:1.6", "scale:1", "power3.out")
        elif sty == "defocus":   # S8: condensed caps hero word, serif aside, plate resolves from blur
            sh.h('<div class="abs o0 hb" style="left:300px;top:340px;display:flex;flex-direction:column;align-items:flex-start;gap:18px"><div class="aside">%s</div><div class="hw"><span>%s</span><span class="nv">%s</span><span>%s</span></div></div>'
                 % (esc(kick.lower()), esc(pre), body, esc(suf)))
            sh.st(".hb", 0, "opacity:1")
            sh.cnt(".nv", 0, num, 0.05, min(0.6, max(0.3, sh.dur * 0.4)), fmt, "steps(6)")
        else:                    # S2: small lead, large keyword, left anchored
            sh.h('<div class="abs o0 hb" style="left:190px;top:292px;width:1500px"><div class="lead">%s</div>'
                 '<div class="key" style="margin-top:20px"><span>%s</span><span class="nv">%s</span><span>%s</span></div></div>' % (esc(kick.lower()), esc(pretty(pre)), body, esc(pretty(suf))))
            sh.st(".hb", 0, "opacity:1")
            sh.cnt(".nv", 0, num, 0.05, min(0.8, max(0.3, sh.dur * 0.5)), fmt, "steps(8)")
        sh.source()


def hero(sh):
    """S8 hero word over a defocused plate. args: bg, ss, lead (serif aside), key (caps word)."""
    a = sh.args
    media_of(sh)
    sh.dim(DIM["hero"])
    blur_in(sh)
    with sh.over():
        sh.h('<div class="abs o0 hb" style="left:300px;top:%dpx;display:flex;align-items:baseline;gap:28px"><div class="aside">%s</div><div class="hw">%s</div></div>' % (a.get("y", 400), esc(a["lead"]), esc(a["key"])))
        sh.st(".hb", 0, "opacity:1")


def date(sh):
    """S7 oblique numerals: small month and day above a large year. args: bg, day, month, year, kicker."""
    a = sh.args
    media_of(sh)
    sh.dim(DIM["date"])
    with sh.over():
        sh.h('<div class="abs" style="left:190px;top:210px"><div class="lead ld o0" style="font-size:75px;font-weight:600">%s %s</div>'
             '<div class="obq ob" style="font-size:340px;margin-top:20px">%s</div>'
             '<div class="kick kk o0" style="margin-top:44px;font-size:64px;font-weight:700">%s</div></div>' % (esc(a["month"].title()), esc(a["day"]), esc(a["year"]), esc(a.get("kicker", ""))))
        sh.st(".ld", 0, "opacity:1")
        sh.st(".kk", 7 * F, "opacity:1")
        sh.ft(".ob", 0, 7 * F, "opacity:.1;color:#8A93A0", "opacity:1;color:%s" % CAPTION, "power3.out")
        sh.ft(".ob", 0, 10 * F, "scale:1.6", "scale:1", "power3.out")


CIRCLE = ('<svg viewBox="0 0 200 100" preserveAspectRatio="none"><path class="cp0" d="M185 28 C 150 -4, 30 -6, 12 40 C -2 84, 90 106, 160 94 C 205 86, 198 34, 140 12" '
          'fill="none" stroke="%s" stroke-width="3.5" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg>' % ACCENT)


def hl_text(text, hi, ann="marker"):
    t = esc(text)
    if hi and hi in text:
        inner = "<i></i><b>%s</b>" % esc(hi) if ann == "marker" else "<b>%s</b>%s" % (esc(hi), CIRCLE)
        return t.replace(esc(hi), '<span class="hl">%s</span>' % inner, 1)
    return t


def doc(sh):
    """Muted parchment document card (our own type, not a copy of any page) over a dimmed clip or photo, with an annotation on the key
    phrase (ann: circle drawn in 8 frames, or marker sweep) and four corner handles. args: bg, head, hi, tag, src, ann."""
    a = sh.args
    ann = a.get("ann", "marker")
    media_of(sh)
    sh.dim(DIM["doc"])
    with sh.over():
        sh.h('<div class="abs" style="left:0;top:40px;width:1920px;height:600px;display:flex;align-items:center;justify-content:center"><div class="card dc" style="position:relative;width:1140px;padding:56px 64px 44px">'
             '<div class="tg">%s</div><div style="height:2px;background:%s;margin:20px 0 26px"></div>'
             '<div class="serif" style="font-weight:700;font-size:66px;line-height:1.15">%s</div>'
             '<div class="sr" style="margin-top:28px">%s</div>'
             '<i class="hd" style="left:-6px;top:-6px"></i><i class="hd" style="right:-6px;top:-6px"></i><i class="hd" style="left:-6px;bottom:-6px"></i><i class="hd" style="right:-6px;bottom:-6px"></i></div></div>'
             % (esc(a.get("tag", "")), rgba(INK, .25), hl_text(a["head"], a.get("hi"), ann), esc(a.get("src", ""))))
        d = sh.dur
        sh.ft(".dc", 0, d, "scale:1", "scale:1.05", "none")
        sh.st(".hd", 6 * F, "opacity:1")
        if ann == "circle":
            sh.ft(".cp0", 10 * F, 8 * F, "strokeDashoffset:1.1", "strokeDashoffset:0", "power2.out")
        else:
            sh.ft(".hl>i", 8 * F, 8 * F, "scaleX:0", "scaleX:1", "power2.out")


def typed(sh):
    """S4 typewriter: pale card, mono 38 px navy ink, 3x38 px caret, 28 characters per second from the first word, scanlines.
    args: bg, text, tag."""
    a = sh.args
    sh.media(a["bg"], move="in", fx=60, fy=40, shift=-180, zoom=0.1)
    sh.dim(0.55)
    words = a["text"].split()
    out, k = [], 0
    for w in words:
        out.append('<span style="white-space:nowrap">%s</span>' % "".join('<span class="ch" id="c%d">%s<i class="cr" id="r%d"></i></span>' % (k + i, esc(c), k + i) for i, c in enumerate(w)))
        k += len(w)
    sh.h('<div class="abs" style="left:960px;top:240px;width:880px"><div style="position:relative;background:%s;padding:48px 56px 52px;border-radius:6px;box-shadow:0 24px 60px rgba(0,0,0,.45)">'
         '<div class="mono">%s</div>'
         '<div style="position:absolute;inset:0;border-radius:6px;background:repeating-linear-gradient(0deg,rgba(0,0,0,.18) 0 1px,transparent 1px 4px);opacity:.5"></div>'
         '<i class="hd" style="left:-6px;top:-6px"></i><i class="hd" style="right:-6px;top:-6px"></i><i class="hd" style="left:-6px;bottom:-6px"></i><i class="hd" style="right:-6px;bottom:-6px"></i></div>'
         '<div class="kick" style="margin-top:34px;font-size:36px;font-weight:600;color:%s">%s</div></div>' % (PALEPAPER, " ".join(out), STONE, esc(a.get("tag", ""))))
    t0 = max(0.12, sh.vt(1, lo=0.1)[0])
    rate = 28.0
    n = k
    for i in range(n):
        t = t0 + i / rate
        sh.st("#c%d" % i, t, "opacity:1")
        sh.st("#r%d" % i, t, "opacity:1")
        sh.st("#r%d" % i, t + 1 / rate, "opacity:0")
    # caret keeps blinking on the last character (every 8 frames)
    tb, on = t0 + n / rate, True
    while tb < sh.dur - 0.05:
        sh.st("#r%d" % (n - 1), tb, "opacity:%d" % (1 if on else 0))
        on = not on
        tb += 8 * F
    sh.st(".hd", 6 * F, "opacity:1")


def blocks(sh):
    """Stacked caps block on ink with a serif italic word across its corner. args: bg, a (italic), b (caps), tag."""
    a = sh.args
    sh.media(a["bg"], move="in", fx=60, fy=40, shift=300, zoom=0.1)
    sh.dim(0.5)
    sh.h('<div class="abs bk o0" style="left:154px;top:300px;background:%s;padding:30px 54px 40px"><div style="font-family:Inter,sans-serif;font-weight:700;font-size:190px;line-height:.9;letter-spacing:-.05em;color:%s;white-space:nowrap">%s</div></div>'
         '<div class="abs it o0" style="left:128px;top:206px;font-family:\'Playfair Display\',serif;font-style:italic;font-weight:500;font-size:112px;line-height:1;color:%s;transform:rotate(-12deg);transform-origin:0 100%%;white-space:nowrap">%s</div>'
         '<div class="kick" style="position:absolute;left:154px;top:%dpx;font-size:36px;font-weight:600;color:%s">%s</div>' % (INK, CAPTION, esc(a["b"]), ACCENT, esc(a["a"].lower()), 300 + 230 + 70, STONE, esc(a.get("tag", ""))))
    ts = sh.vt(4, lo=0.05)
    sh.st(".it", ts[0], "opacity:1")
    sh.st(".bk", ts[min(2, len(ts) - 1)], "opacity:1")


def bars(sh):
    """Valuation bars on ink, restrained: stone bars, accent for the deal, an arrow from the pre-deal bar to the deal. args: series 'LABEL:value|...', label, src."""
    a = sh.args
    ser = [(x.split(":")[0], float(x.split(":")[1])) for x in a["series"].split("|")]
    sh.h('<div class="abs bw" style="left:0;top:0;width:1920px;height:1080px;transform-origin:50% 55%">')
    sh.h('<div class="c kick kk" style="top:110px">%s</div>' % esc(a.get("label", "")))
    base, hmax, w, gap = 560, 330, 230, 150
    x0 = 960 - (len(ser) * w + (len(ser) - 1) * gap) // 2
    ts = sh.vt(len(ser), lo=0.0)
    ts = [min(max(t, 0.05 + 0.18 * i), max(sh.dur - 0.7, 0.05)) for i, t in enumerate(ts)]
    tops = []
    for i, (lab, v) in enumerate(ser):
        hh = max(6, int(hmax * v / 1000))
        x = x0 + i * (w + gap)
        tops.append((x + w // 2, base - hh))
        col = ACCENT if i == len(ser) - 1 else STONE
        txt = "$%dM" % v if v < 1000 else "$1B"
        sh.h('<div class="col" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s;opacity:.16"></div>' % (x, base - hh, w, hh, col))
        sh.h('<div class="col b%d" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s"></div>' % (i, x, base - hh, w, hh, col))
        sh.h('<div class="abs num v%d" style="left:%dpx;top:%dpx;width:%dpx;text-align:center;font-size:46px;color:%s">%s</div>' % (i, x, base - hh - 70, w, PAPER if i < len(ser) - 1 else ACCENT, txt))
        sh.h('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;text-align:center;font-family:Inter,sans-serif;font-weight:600;font-size:34px;letter-spacing:.06em;color:%s">%s</div>' % (x - 30, base + 20, w + 60, STONE, esc(lab)))
        sh.ft(".b%d" % i, ts[i], 0.5, "scaleY:0.25", "scaleY:1", "power3.out")
        sh.ft(".v%d" % i, ts[i] + 0.15, 0.3, "opacity:.25;y:10", "opacity:1;y:0", "power3.out")
    sh.h('<i class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:2px;background:%s;opacity:.35"></i>' % (x0 - 60, base, len(ser) * w + (len(ser) - 1) * gap + 120, PAPER))
    if len(ser) >= 3:   # annotation arrow: from the April 2012 value to the deal value
        (xa, ya), (xb, yb) = tops[-2], tops[-1]
        sh.h('<svg class="abs" style="left:0;top:0;width:1920px;height:1080px;overflow:visible" viewBox="0 0 1920 1080"><path class="ar" d="M%d %d C %d %d, %d %d, %d %d" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>'
             '<path class="ar" d="M%d %d L%d %d L%d %d" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg>'
             % (xa + 60, ya - 90, xa + 160, ya - 260, xb - 160, yb - 260, xb - 24, yb - 100, ACCENT, xb - 70, yb - 112, xb - 24, yb - 100, xb - 38, yb - 150, ACCENT))
        sh.ft(".ar", min(ts[-1] + 0.3, sh.dur - 0.5), 0.3, "strokeDashoffset:1.1", "strokeDashoffset:0", "power2.out")
    sh.h('</div>')
    sh.source()
    sh.ft(".kk", 0.0, 0.3, "opacity:.4;y:8", "opacity:1;y:0", "power3.out")
    sh.ft(".bw", 0, sh.dur, "scale:1", "scale:1.06", "none")


def dots(sh):
    """n people as dots with a counting numeral, on ink. args: n, label, src."""
    a = sh.args
    n = int(a["n"])
    d, g = 74, 36
    top, rows = 290, (7, n - 7)
    sh.h('<div class="abs dw" style="left:0;top:0;width:1920px;height:1080px;transform-origin:50% 45%">')
    sh.h('<div class="c num nm" style="top:70px;font-size:150px;text-shadow:0 0 18px rgba(255,255,255,.45)"><span class="nv">0</span></div>')
    k = 0
    for r, cnt_ in enumerate(rows):
        x0 = 960 - (cnt_ * d + (cnt_ - 1) * g) // 2
        for c in range(cnt_):
            sh.h('<i class="dot p%d" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx"></i>' % (k, x0 + c * (d + g), top + r * (d + g), d, d))
            k += 1
    sh.h('<div class="c kick kk" style="top:%dpx">%s</div>' % (top + 2 * (d + g) + 6, esc(a.get("label", ""))))
    sh.h('</div>')
    sh.source()
    ts = sh.vt(n, lo=0.1)
    ts = [min(0.1 + i * min(0.07, (sh.dur - 0.5) / n), sh.dur - 0.3) for i in range(n)] if len(sh.sp) < 2 else ts
    for i in range(n):
        sh.ft(".p%d" % i, ts[i], 0.22, "opacity:0;scale:.2", "opacity:1;scale:1", "back.out(2)")
    sh.cnt(".nv", 0, n, 0.1, min(0.9, sh.dur * 0.6), "i", "none")
    sh.ft(".dw", 0, sh.dur, "scale:1", "scale:1.06", "none")
    for i in range(n):   # a soft pulse travels across the dots after they land
        t0 = min(ts[i] + 0.3 + 0.04 * i, max(sh.dur - 0.5, 0.1))
        sh.ft(".p%d" % i, t0, 0.2, "scale:1", "scale:1.16", "sine.inOut")
        sh.ft(".p%d" % i, t0 + 0.2, 0.2, "scale:1.16", "scale:1", "sine.inOut")
    sh.ft(".kk", 0.05, 0.3, "opacity:0;y:10", "opacity:1;y:0", "power3.out")


def split(sh):
    """13 against 1B over a dimmed city photo, a held thesis card. args: bg, a, b, la, lb."""
    a = sh.args
    media_of(sh)
    sh.dim(DIM["split"])
    with sh.over():
        for side, key, lab, cx in (("l", "a", "la", 480), ("r", "b", "lb", 1440)):
            sh.h('<div class="abs num s%s o0" style="left:%dpx;top:260px;width:800px;text-align:center;font-size:250px;text-shadow:0 0 18px rgba(255,255,255,.4)">%s</div>' % (side, cx - 400, esc(a[key])))
            sh.h('<div class="abs kick k%s o0" style="left:%dpx;top:540px;width:800px;text-align:center;font-size:48px;font-weight:700;letter-spacing:.1em">%s</div>' % (side, cx - 400, esc(a[lab])))
        sh.h('<i class="abs vr" style="left:959px;top:230px;width:3px;height:380px;background:%s;transform-origin:50%% 0"></i>' % ACCENT)
        ts = sh.vt(6, lo=0.1)
        sh.st(".sl", 0.05, "opacity:1")
        sh.st(".kl", 0.05, "opacity:1")
        sh.ft(".vr", 0.15, 0.3, "scaleY:0", "scaleY:1", "power3.out")
        t2 = min(max(sh.dur * 0.5, 1.6), max(sh.dur - 0.9, 0.35))
        sh.st(".sr", t2, "opacity:1")
        sh.st(".kr", t2, "opacity:1")
        sh.ft(".sr", t2 + 0.4, max(sh.dur - t2 - 0.4, 0.1), "color:%s" % CAPTION, "color:%s" % ACCENT, "none")


def swap(sh):
    """Burbn is struck through and replaced by Instagram. args: bg, a, b."""
    a = sh.args
    media_of(sh)
    sh.dim(DIM["swap"])
    with sh.over():
        sh.h('<div class="c num sa" style="top:200px;font-size:128px">%s</div><i class="rule st" style="left:%dpx;top:%dpx;width:%dpx;height:6px"></i>'
             % (esc(a["a"]), 960 - int(len(a["a"]) * 128 * 0.66 / 2), 200 + 64, int(len(a["a"]) * 128 * 0.66)))
        sh.h('<div class="c num sb o0" style="top:340px;font-size:128px">%s</div><i class="rule sbr" style="left:%dpx;top:%dpx;width:160px"></i>' % (esc(a["b"]), 880, 500))
        ts = sh.vt(4, lo=0.2)
        sh.ft(".st", 0.2, 0.2, "scaleX:0", "scaleX:1", "power3.out")
        sh.ft(".sa", 0.45, 0.2, "opacity:1", "opacity:.35", "power2.out")
        sh.st(".sb", 0.45, "opacity:1")
        sh.ft(".sbr", 0.6, 0.3, "scaleX:0", "scaleX:1", "power3.out")


def linecard(sh):
    """S3 line card: the whole line in one frame on a flat colour, Inter 600 90 px, left 170 px, vertical centre 49%, one keyword
    with an underline (ink and alert themes) or a marker bar (paper theme). args: text, hi, theme (ink, paper, alert)."""
    a = sh.args
    th = a.get("theme", "ink")
    bg, fg = (WHITE, INK) if th == "paper" else (INK, CAPTION)
    col = ALERT if th == "alert" else ACCENT
    text, hi = a["text"], a.get("hi", "")
    t = esc(text)
    if hi and hi in text:
        if th == "paper":
            rep = '<span class="hl" style="white-space:nowrap"><i></i><b>%s</b></span>' % esc(hi)
        else:
            rep = ('<span style="position:relative;color:%s;white-space:nowrap">%s<svg class="ul" viewBox="0 0 100 10" preserveAspectRatio="none" style="position:absolute;left:0;bottom:-6px;width:100%%;height:14px;overflow:visible">'
                   '<path d="M0 6 C 25 2, 70 9, 100 4" fill="none" stroke="%s" stroke-width="1.8" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg></span>' % (col, esc(hi), col))
        t = t.replace(esc(hi), rep, 1)
    sh.h('<div class="abs" style="left:0;top:0;width:1920px;height:1058px;background:%s;display:flex;align-items:center"><div class="ln" style="margin-left:170px;width:1500px;color:%s">%s</div></div>' % (bg, fg, t))
    if th == "paper":
        sh.ft(".hl>i", 6 * F, 8 * F, "scaleX:0", "scaleX:1", "power2.out")
    else:
        sh.ft(".ul path", 8 * F, 8 * F, "strokeDashoffset:1.1", "strokeDashoffset:0", "power2.out")
    sh.h('<div class="abs" style="left:0;top:1058px;width:1920px;height:22px;background:%s"></div>' % bg)


def endplate(sh):
    """Brand end plate over a dimmed skyline. args: name, handle, line."""
    a = sh.args
    sh.media("P22", move="in", fx=50, fy=60)
    sh.dim(0.7)
    sh.h('<div class="abs ew" style="left:0;top:0;width:1920px;height:1080px;transform-origin:50% 50%">')
    sh.h('<div class="c num en" style="top:300px;font-size:150px;letter-spacing:.32em;padding-left:.32em">%s</div>' % esc(a["name"]))
    sh.h('<i class="rule er" style="left:%dpx;top:490px;width:140px"></i>' % 890)
    sh.h('<div class="c eh" style="top:520px;font-family:Poppins,sans-serif;font-weight:500;font-size:48px;color:%s">%s</div>' % (ACCENT, esc(a["handle"])))
    sh.h('<div class="c el" style="top:595px;font-family:Inter,sans-serif;font-size:30px;letter-spacing:.06em;color:%s">%s</div>' % (STONE, esc(a.get("line", ""))))
    sh.h('</div>')
    sh.ft(".ew", 0, sh.dur, "scale:1", "scale:1.06", "none")
    sh.ft(".en", 0.35, 0.6, "opacity:0;y:20", "opacity:1;y:0", "power3.out")
    sh.ft(".er", 0.7, 0.5, "scaleX:0", "scaleX:1", "power3.out")
    sh.ft(".eh", 0.9, 0.4, "opacity:0;y:12", "opacity:1;y:0", "power3.out")
    sh.ft(".el", 1.1, 0.4, "opacity:0", "opacity:1", "power2.out")


RECIPES = {f.__name__: f for f in [footage, photo, cut, stat, hero, date, doc, typed, blocks, bars, dots, split, swap, linecard, endplate]}
