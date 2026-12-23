#!/usr/bin/env python3
"""Documentary shot recipes. Each takes a comp_lib.Shot and emits HTML + GSAP calls.
Marker syntax in SCRIPT.md: [S recipe|key:value|...]. Real media first: footage, photo, then graphics laid over a
graded clip or photo (stat, date, doc, quote, split, swap), and a few graphic-only plates (dots, bars, typecard, endplate).
Layout: content lives in y 60..640 (the caption lane and its scrim start at y 640). Colours only from palette.py."""
from comp_lib import *
import comp_lib
from palette import INK, PAPER, ACCENT, STONE, ALERT, PARCHMENT, rgba

add_css("""
.hl{position:relative;display:inline-block}.hl>b{position:relative;font-weight:inherit}
.hl>i{position:absolute;left:-8px;right:-8px;top:52%;bottom:4%;background:__ACCENT__;opacity:.45;mix-blend-mode:multiply;transform-origin:0 50%}
.card{position:absolute;background:__PARCH__;color:__INK__;border-radius:10px;box-shadow:0 24px 60px rgba(0,0,0,.45)}
.card .tg{font-family:'Poppins',sans-serif;font-weight:500;font-size:22px;letter-spacing:.16em;color:__ALERTINK__;text-transform:uppercase}
.card .sr{font-family:'Inter',sans-serif;font-size:20px;color:__INK62__}
.qw{display:inline-block;opacity:0}
.dot{position:absolute;border-radius:50%;background:__PAPER__}
.col{position:absolute;transform-origin:50% 100%}
""")

TOP = 60


def media_of(sh, key="bg", default_move="in", **kw):
    a = sh.args
    sh.media(a[key], ss=float(a.get("ss", 0)), move=a.get("dir", default_move), fx=float(a.get("fx", 50)), fy=float(a.get("fy", 50)), **kw)


def footage(sh):
    a = sh.args
    sh.media(a["clip"], ss=float(a.get("ss", 0)), move=a.get("push", "in"), fx=float(a.get("fx", 50)), fy=float(a.get("fy", 50)))
    sh.lower_third()


def photo(sh):
    a = sh.args
    sh.media(a["img"], move=a.get("dir", "in"), fx=float(a.get("fx", 50)), fy=float(a.get("fy", 50)))
    sh.lower_third()


def stat(sh):
    """Count-up number over a darkened clip or photo. args: bg, num, prefix, suffix, kicker, src, fmt (i, c)."""
    a = sh.args
    media_of(sh)
    sh.dim(0.55)
    num = int(float(a["num"]))
    pre, suf = a.get("prefix", ""), a.get("suffix", "")
    fmt = "c" if a.get("fmt") == "c" else "i"
    body = f"{num:,}" if fmt == "c" else str(num)
    final = pre + body + suf
    size = int(min(140, 1500 / (0.66 * len(final))))
    sh.h('<div class="c kick kk" style="top:300px">%s</div>' % esc(a.get("kicker", "")))
    sh.h('<div class="c" style="top:360px"><div style="display:inline-block;position:relative"><div class="num" style="font-size:%dpx;visibility:hidden">%s</div>'
         '<div class="num nm" style="position:absolute;left:0;top:0;font-size:%dpx"><span>%s</span><span class="nv">%s</span><span>%s</span></div></div></div>'
         % (size, esc(final), size, esc(pre), body, esc(suf)))
    rw = 120
    sh.h('<i class="rule rl" style="left:%dpx;top:%dpx;width:%dpx"></i>' % (960 - rw // 2, 360 + size + 36, rw))
    sh.source()
    sh.ft(".kk", 0.02, 0.3, "opacity:0;y:12", "opacity:1;y:0", "power3.out")
    sh.ft(".nm", 0.02, 0.3, "opacity:0;y:18;scale:.97", "opacity:1;y:0;scale:1", "power3.out")
    sh.cnt(".nv", 0, num, 0.05, min(0.9, max(0.4, sh.dur * 0.55)), fmt, "power2.out")
    sh.ft(".rl", 0.25, 0.4, "scaleX:0", "scaleX:1", "power3.out")


def date(sh):
    """Date plate over a darkened clip or photo. args: bg, day, month, year, kicker."""
    a = sh.args
    media_of(sh)
    sh.dim(0.58)
    sh.h('<div class="c kick kk" style="top:230px">%s</div>' % esc(a.get("kicker", "")))
    sh.h('<div class="c num dd" style="top:290px;font-size:230px">%s</div>' % esc(a["day"]))
    sh.h('<div class="c dm" style="top:530px;font-family:Poppins,sans-serif;font-weight:500;font-size:52px;letter-spacing:.2em;color:%s">%s %s</div>' % (PAPER, esc(a["month"]), esc(a["year"])))
    sh.h('<i class="rule rl" style="left:%dpx;top:515px;width:120px"></i>' % 900)
    sh.ft(".kk", 0.02, 0.3, "opacity:0;y:12", "opacity:1;y:0", "power3.out")
    sh.ft(".dd", 0.02, 0.4, "opacity:0;y:30", "opacity:1;y:0", "power3.out")
    sh.ft(".dm", 0.18, 0.4, "opacity:0;y:14", "opacity:1;y:0", "power3.out")
    sh.ft(".rl", 0.2, 0.4, "scaleX:0", "scaleX:1", "power3.out")


def hl_text(text, hi, cls="hl"):
    t = esc(text)
    if hi and hi in text:
        return t.replace(esc(hi), '<span class="%s"><i></i><b>%s</b></span>' % (cls, esc(hi)), 1)
    return t


def doc(sh):
    """Muted parchment document card (our own type, not a copy of any page) over a dimmed clip or photo, with an accent marker sweep."""
    a = sh.args
    media_of(sh)
    sh.dim(0.66)
    sh.h('<div class="abs" style="left:0;top:40px;width:1920px;height:600px;display:flex;align-items:center;justify-content:center"><div class="card dc" style="position:relative;width:1140px;padding:56px 64px 44px">'
         '<div class="tg">%s</div><div style="height:2px;background:%s;margin:20px 0 26px"></div>'
         '<div class="serif" style="font-weight:700;font-size:66px;line-height:1.15">%s</div>'
         '<div class="sr" style="margin-top:28px">%s</div></div></div>' % (esc(a.get("tag", "")), rgba(INK, .25), hl_text(a["head"], a.get("hi")), esc(a.get("src", ""))))
    d = sh.dur
    sh.ft(".dc", 0, 0.4, "opacity:0;y:40;scale:1", "opacity:1;y:0;scale:1.02", "power3.out")
    sh.ft(".dc", 0.4, max(d - 0.4, 0.2), "scale:1.02", "scale:1.07", "none")
    sh.ft(".hl>i", 0.55, 0.4, "scaleX:0", "scaleX:1", "power2.out")


def quote(sh):
    """Quote over a darkened portrait, word-synced reveal, accent keyword phrase. args: bg, text, hi, tag."""
    a = sh.args
    big = len(a["text"]) < 20
    right = a.get("side") == "r"   # text on the right when the face sits left of centre
    sh.media(a["bg"], move="in", fx=60, fy=40, shift=-180 if right else 300, zoom=0.1)
    sh.dim(0.62)
    words = a["text"].split()
    hi = a.get("hi", "")
    hw = hi.split()
    out = []
    for i, w in enumerate(words):
        c = ' style="color:%s"' % ACCENT if hw and w in hw else ""
        out.append('<span class="qw"%s>%s%s%s</span>' % (c, "&ldquo;" if i == 0 else "", esc(w), "&rdquo;" if i == len(words) - 1 else ""))
    size = 120 if big else (64 if right else 74)
    sh.h('<div class="abs" style="left:%dpx;top:150px;width:860px;height:420px;display:flex;flex-direction:column;justify-content:center">'
         '<i class="rule rl" style="position:relative;display:block;width:96px;margin-bottom:34px"></i>'
         '<div class="serif" style="font-weight:600;font-size:%dpx;line-height:1.18;color:%s;text-shadow:0 3px 24px %s">%s</div>'
         '<div style="margin-top:34px;font-family:Poppins,sans-serif;font-weight:500;font-size:26px;letter-spacing:.16em;color:%s">%s</div></div>'
         % (980 if right else 154, size, PAPER, rgba(INK, .7), " ".join(out), STONE, esc(a.get("tag", ""))))
    ts = sh.vt(len(words), lo=0.15)
    for i, t in enumerate(ts):
        sh.ft(".qw:nth-child(%d)" % (i + 1), t - 0.05, 0.25, "opacity:0;y:12", "opacity:1;y:0", "power3.out")
    sh.ft(".rl", 0.05, 0.4, "scaleX:0", "scaleX:1", "power3.out")


def bars(sh):
    """Valuation bars on ink, restrained: stone bars, accent for the deal. args: series 'LABEL:value|...', label, src."""
    a = sh.args
    ser = [(x.split(":")[0], float(x.split(":")[1])) for x in a["series"].split("|")]
    sh.h('<div class="abs bw" style="left:0;top:0;width:1920px;height:1080px;transform-origin:50% 55%">')
    sh.h('<div class="c kick kk" style="top:110px">%s</div>' % esc(a.get("label", "")))
    base, hmax, w, gap = 560, 330, 230, 150
    x0 = 960 - (len(ser) * w + (len(ser) - 1) * gap) // 2
    ts = sh.vt(len(ser), lo=0.0)
    ts = [min(max(t, 0.05 + 0.18 * i), max(sh.dur - 0.7, 0.05)) for i, t in enumerate(ts)]
    for i, (lab, v) in enumerate(ser):
        hh = max(6, int(hmax * v / 1000))
        x = x0 + i * (w + gap)
        col = ACCENT if i == len(ser) - 1 else STONE
        txt = "$%dM" % v if v < 1000 else "$1B"
        sh.h('<div class="col" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s;opacity:.16"></div>' % (x, base - hh, w, hh, col))   # ghost bar, visible from frame 0
        sh.h('<div class="col b%d" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s"></div>' % (i, x, base - hh, w, hh, col))
        sh.h('<div class="abs num v%d" style="left:%dpx;top:%dpx;width:%dpx;text-align:center;font-size:46px;color:%s">%s</div>' % (i, x, base - hh - 70, w, PAPER if i < len(ser) - 1 else ACCENT, txt))
        sh.h('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;text-align:center;font-family:Inter,sans-serif;font-weight:500;font-size:25px;letter-spacing:.08em;color:%s">%s</div>' % (x - 30, base + 20, w + 60, STONE, esc(lab)))
        sh.ft(".b%d" % i, ts[i], 0.5, "scaleY:0.25", "scaleY:1", "power3.out")
        sh.ft(".v%d" % i, ts[i] + 0.15, 0.3, "opacity:.25;y:10", "opacity:1;y:0", "power3.out")
    sh.h('<i class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:2px;background:%s;opacity:.35"></i>' % (x0 - 60, base, len(ser) * w + (len(ser) - 1) * gap + 120, PAPER))
    sh.h('</div>')
    sh.source()
    sh.ft(".kk", 0.0, 0.3, "opacity:.4;y:8", "opacity:1;y:0", "power3.out")
    sh.ft(".bw", 0, sh.dur, "scale:1;x:0", "scale:1.1;x:-40", "none")


def dots(sh):
    """n people as dots with a counting numeral, on ink. args: n, label, src."""
    a = sh.args
    n = int(a["n"])
    d, g = 74, 36
    top, rows = 290, (7, n - 7)
    sh.h('<div class="abs dw" style="left:0;top:0;width:1920px;height:1080px;transform-origin:50% 45%">')
    sh.h('<div class="c num nm" style="top:70px;font-size:150px"><span class="nv">0</span></div>')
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
    sh.ft(".dw", 0, sh.dur, "scale:1", "scale:1.07", "none")   # continuous slow push
    for i in range(n):   # a soft pulse travels across the dots after they land
        t0 = min(ts[i] + 0.3 + 0.04 * i, max(sh.dur - 0.5, 0.1))
        sh.ft(".p%d" % i, t0, 0.2, "scale:1", "scale:1.16", "sine.inOut")
        sh.ft(".p%d" % i, t0 + 0.2, 0.2, "scale:1.16", "scale:1", "sine.inOut")
    sh.ft(".kk", 0.05, 0.3, "opacity:0;y:10", "opacity:1;y:0", "power3.out")


def split(sh):
    """13 against 1B over a dimmed city photo. args: bg, a, b, la, lb."""
    a = sh.args
    media_of(sh)
    sh.dim(0.62)
    for side, key, lab, cx in (("l", "a", "la", 480), ("r", "b", "lb", 1440)):
        sh.h('<div class="abs num s%s" style="left:%dpx;top:260px;width:800px;text-align:center;font-size:250px">%s</div>' % (side, cx - 400, esc(a[key])))
        sh.h('<div class="abs kick k%s" style="left:%dpx;top:540px;width:800px;text-align:center;font-size:30px">%s</div>' % (side, cx - 400, esc(a[lab])))
    sh.h('<i class="abs vr" style="left:959px;top:230px;width:3px;height:380px;background:%s;transform-origin:50%% 0"></i>' % ACCENT)
    sh.ft(".sl", 0, 0.35, "opacity:0;y:24", "opacity:1;y:0", "power3.out")
    sh.ft(".kl", 0.1, 0.3, "opacity:0", "opacity:1", "power2.out")
    sh.ft(".vr", 0.15, 0.45, "scaleY:0", "scaleY:1", "power3.out")
    t2 = min(0.55, max(sh.dur - 0.9, 0.35))
    sh.ft(".sr", t2, 0.4, "opacity:0;y:24;scale:.96", "opacity:1;y:0;scale:1", "power3.out")
    sh.ft(".kr", t2 + 0.1, 0.3, "opacity:0", "opacity:1", "power2.out")
    sh.ft(".sr", t2 + 0.4, max(sh.dur - t2 - 0.4, 0.1), "color:%s" % PAPER, "color:%s" % ACCENT, "none")


def swap(sh):
    """Burbn is struck through and replaced by Instagram. args: bg, a, b."""
    a = sh.args
    media_of(sh)
    sh.dim(0.62)
    sh.h('<div class="c num sa" style="top:200px;font-size:128px">%s</div><i class="rule st" style="left:%dpx;top:%dpx;width:%dpx;height:6px"></i>'
         % (esc(a["a"]), 960 - int(len(a["a"]) * 128 * 0.66 / 2), 200 + 64, int(len(a["a"]) * 128 * 0.66)))
    sh.h('<div class="c num sb" style="top:340px;font-size:128px">%s</div><i class="rule sbr" style="left:%dpx;top:%dpx;width:160px"></i>' % (esc(a["b"]), 880, 500))
    sh.ft(".sa", 0, 0.3, "opacity:0;y:16", "opacity:1;y:0", "power3.out")
    sh.ft(".st", 0.2, 0.3, "scaleX:0", "scaleX:1", "power3.out")
    sh.ft(".sa", 0.45, 0.3, "opacity:1", "opacity:.35", "power2.out")
    sh.ft(".sb", 0.4, 0.4, "opacity:0;y:30", "opacity:1;y:0", "power3.out")
    sh.ft(".sbr", 0.6, 0.4, "scaleX:0", "scaleX:1", "power3.out")


def typecard(sh):
    """Restrained type plate on ink for moments with no footage. args: text, theme (alert for the turn)."""
    a = sh.args
    col = ALERT if a.get("theme") == "alert" else ACCENT
    sh.h('<div class="abs" style="left:0;top:0;width:1920px;height:1080px;background:radial-gradient(ellipse at 50%% 42%%,%s 0,%s 55%%)"></div>' % (rgba(col, .28), rgba(INK, 0)))
    sh.h('<i class="abs tr" style="left:%dpx;top:230px;width:96px;height:3px;background:%s;transform-origin:0 50%%"></i>' % (960 - 48, col))
    sh.h('<div class="c serif tx" style="top:290px;font-weight:600;font-size:140px;line-height:1.1;color:%s">%s</div>' % (PAPER, esc(a["text"])))
    sh.ft(".tr", 0, 0.5, "scaleX:0", "scaleX:1", "power3.out")
    sh.ft(".tx", 0.05, 0.6, "opacity:0;y:24;scale:1.03", "opacity:1;y:0;scale:1", "power3.out")
    sh.ft(".tx", 0.65, max(sh.dur - 0.65, 0.2), "scale:1", "scale:1.03", "none")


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
    sh.ft(".ew", 0, sh.dur, "scale:1", "scale:1.08", "none")
    sh.ft(".en", 0.35, 0.6, "opacity:0;y:20", "opacity:1;y:0", "power3.out")
    sh.ft(".er", 0.7, 0.5, "scaleX:0", "scaleX:1", "power3.out")
    sh.ft(".eh", 0.9, 0.4, "opacity:0;y:12", "opacity:1;y:0", "power3.out")
    sh.ft(".el", 1.1, 0.4, "opacity:0", "opacity:1", "power2.out")


RECIPES = {f.__name__: f for f in [footage, photo, stat, date, doc, quote, bars, dots, split, swap, typecard, endplate]}
