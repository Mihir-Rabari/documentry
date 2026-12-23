#!/usr/bin/env python3
"""Fast-reel shot recipes. Each takes a comp_lib.Shot and emits HTML + GSAP calls.
Marker syntax in SCRIPT.md: [S recipe|key:value|...]. Common keys: text (use / for line breaks), theme (ink, paper, yellow, blue), n (variant).
Layout: content lives in y 60..780 (the caption lane is y 850..990). All graphics are original: CSS shapes, gradients and type only."""
from comp_lib import *

TOP, H = 60, 720          # content band
CX = 960


def lines_of(sh, key="text"):
    return [x.strip() for x in sh.args.get(key, "").split("/") if x.strip()]


def kicker(sh, text, y=64, at=0.12):
    """Small uppercase label chip, accent colour."""
    sh.h('<div class="abs kk" style="left:0;top:%dpx;width:1920px;text-align:center"><span style="display:inline-block;font-weight:800;font-size:40px;letter-spacing:.14em;'
         'text-transform:uppercase;padding:10px 26px;border-radius:12px;background:%s;color:%s">%s</span></div>' % (y, sh.acc, "#fff" if sh.theme in ("paper", "yellow") else "#101014", esc(text)))
    sh.ft(".kk", at, 0.26, "opacity:0;y:-24", "opacity:1;y:0", "back.out(2)")


def slam(sh):
    """Giant 1 to 3 line headline filling the frame. Four entrance variants chosen by n."""
    ls = lines_of(sh)
    size = fit(ls, 1640, H - 40)
    body = "".join('<div class="ln"><span class="big sl%d" style="font-size:%dpx;color:%s">%s</span></div>'
                   % (i, size, sh.acc if (i == len(ls) - 1 and len(ls) > 1) else sh.fg, esc(x)) for i, x in enumerate(ls))
    sh.h('<div class="ctr">%s</div>' % body)
    v = sh.n % 4
    for i in range(len(ls)):
        sel = ".sl%d" % i
        d = i * 0.07
        first = sh.abs0 < 0.5
        if v == 0:
            sh.ft(sel, d, 0.26, "y:%d;rotate:3;opacity:0" % (size * 1.1), "y:0;rotate:0;opacity:1", "power4.out")
        elif v == 1:
            sh.ft(sel, d, 0.26, "x:%d;opacity:0" % ((-1 if i % 2 == 0 else 1) * 1500), "x:0;opacity:1", "power4.out")
        elif v == 2:
            sh.ft(sel, d, 0.3, "scale:%s;opacity:%d" % ("1.04" if first else "2.2", 1 if first else 0), "scale:1;opacity:1", "expo.out")
        else:
            sh.ft(sel, d, 0.34, "scale:.4;rotate:-6;opacity:0", "scale:1;rotate:0;opacity:1", "back.out(2.4)")
    if len(ls) >= 1:
        y = TOP + H // 2 + int(len(ls) * size * 0.49) + 14
        sh.h('<i class="bar ub" style="left:%dpx;top:%dpx;width:%dpx;background:%s"></i>' % (CX - 160, min(y, 790), 320, sh.acc))
        sh.ft(".ub", 0.2, 0.35, "scaleX:0", "scaleX:1", "power3.out")
    sh.ft(".sl%d" % (len(ls) - 1), sh.dur * 0.55, 0.25, "y:0", "y:-6", "sine.inOut")


def stat(sh):
    """Big count-up number with a label chip and a highlighter bar. args: num, prefix, suffix, kicker, fmt (i, c, b)."""
    a = sh.args
    num = int(float(a["num"]))
    pre, suf = a.get("prefix", ""), a.get("suffix", "")
    fmt = "i" if a.get("fmt") == "i" else "c"
    final = pre + (f"{num:,}" if fmt == "c" else str(num)) + suf
    size = int(min(360, 1640 / (0.64 * len(final))))
    y0 = 380 - size // 2
    sh.h('<div class="abs big nm" style="left:0;top:%dpx;width:1920px;font-size:%dpx;color:%s">'
         '<span>%s</span><span class="nv">%s</span><span>%s</span></div>' % (y0, size, sh.fg, esc(pre), final[len(pre):len(final) - len(suf)], esc(suf)))
    bw = min(1500, int(len(final) * size * 0.6))
    sh.h('<i class="bar hb" style="left:%dpx;top:%dpx;width:%dpx;background:%s;height:%dpx"></i>' % (CX - bw // 2, y0 + int(size * 1.02), bw, sh.acc, max(14, size // 16)))
    if a.get("kicker"):
        kicker(sh, a["kicker"], 80)
    ct = min(0.7, max(0.35, sh.dur * 0.5))
    sh.ft(".nm", 0, 0.22, "scale:1.35;opacity:0", "scale:1;opacity:1", "power4.out")
    sh.cnt(".nv", 0, num, 0.05, ct, fmt, "power2.out")
    sh.ft(".hb", 0.25, 0.4, "scaleX:0", "scaleX:1", "power3.out")


def date(sh):
    """Calendar card that flips in. args: day, month, year, kicker."""
    a = sh.args
    sh.h('<div class="card dc" style="left:610px;top:%dpx;width:700px;height:640px;overflow:hidden">'
         '<div style="height:150px;background:%s;color:%s;font-weight:900;font-size:84px;letter-spacing:.12em;text-align:center;line-height:150px">%s</div>'
         '<div class="big" style="font-size:%dpx;line-height:1;margin-top:10px;color:#101014">%s</div>'
         '<div class="big" style="font-size:110px;line-height:1;margin-top:6px;color:#101014">%s</div></div>'
         % (110 if a.get("kicker") else 80, "#E5362B" if sh.theme != "blue" else "#101014", "#fff", esc(a["month"]), 300 if len(a["day"]) < 3 else 230, esc(a["day"]), esc(a["year"])))
    if a.get("kicker"):
        kicker(sh, a["kicker"], 40)
    sh.ft(".dc", 0, 0.34, "scaleY:.05;rotate:-8;y:60;opacity:0", "scaleY:1;rotate:0;y:0;opacity:1", "back.out(1.8)")
    sh.ft(".dc", 0.4, max(0.3, sh.dur - 0.4), "rotate:0", "rotate:2", "sine.inOut")


PHOTOS = [("#FF9A3C", "#C2185B"), ("#2BD4C6", "#2447F5"), ("#FFD21F", "#FF5A36"), ("#9B5DE5", "#F15BB5"),
          ("#00C896", "#0B6E99"), ("#FF6B6B", "#FFD93D"), ("#4D96FF", "#6BCB77"), ("#F72585", "#7209B7")]


def photo_html(i, cls, extra=""):
    c1, c2 = PHOTOS[i % len(PHOTOS)]
    return ('<div class="%s" style="background:linear-gradient(160deg,%s,%s);position:relative;overflow:hidden;%s">'
            '<i style="position:absolute;left:58%%;top:16%%;width:26%%;height:26%%;border-radius:50%%;background:rgba(255,255,255,.85)"></i>'
            '<i style="position:absolute;left:-10%%;top:62%%;width:80%%;height:70%%;border-radius:50%%;background:rgba(0,0,0,.28)"></i>'
            '<i style="position:absolute;left:34%%;top:70%%;width:90%%;height:80%%;border-radius:50%%;background:rgba(0,0,0,.4)"></i></div>' % (cls, c1, c2, extra))


def phone(sh):
    """A phone with a square photo post, a filter sweep and a like counter. Original artwork."""
    sh.h('<div class="abs big pt" style="left:120px;top:250px;width:900px;font-size:170px;text-align:left;line-height:.95;color:%s">ONE<br>THING</div>' % sh.fg)
    sh.h('<div class="abs ph" style="left:1130px;top:30px;width:420px;height:790px;border-radius:64px;background:#17171C;border:12px solid #2c2c34;box-shadow:0 40px 90px rgba(0,0,0,.5);overflow:hidden">'
         '<div style="height:96px;display:flex;align-items:center;padding:0 26px"><i style="width:56px;height:56px;border-radius:50%%;background:linear-gradient(135deg,#FFD21F,#E5362B)"></i>'
         '<i style="margin-left:16px;width:140px;height:20px;border-radius:10px;background:#444"></i></div>'
         '<div style="width:396px;height:396px">%s</div>'
         '<div style="padding:22px 26px"><svg class="hr" width="64" height="58" viewBox="0 0 64 58"><path d="M32 56 C4 34 2 12 18 6 C26 3 31 9 32 13 C33 9 38 3 46 6 C62 12 60 34 32 56Z" fill="#E5362B"/></svg>'
         '<i style="display:block;margin-top:20px;width:200px;height:20px;border-radius:10px;background:#555"></i><i style="display:block;margin-top:14px;width:300px;height:16px;border-radius:8px;background:#3a3a42"></i></div></div>'
         % photo_html(0, "pimg", "width:100%;height:100%"))
    sh.ft(".pt", 0, 0.28, "x:-400;opacity:0", "x:0;opacity:1", "power4.out")
    sh.ft(".ph", 0, 0.4, "y:700;rotate:8", "y:0;rotate:-3", "back.out(1.4)")
    sh.ft(".pimg", 0.3, 0.45, "filter:hue-rotate(0deg) saturate(1)", "filter:hue-rotate(60deg) saturate(1.6)", "sine.inOut")
    sh.ft(".hr", 0.35, 0.3, "scale:0", "scale:1", "back.out(3)")
    sh.ft(".ph", 0.45, max(0.3, sh.dur - 0.45), "rotate:-3;y:0", "rotate:-1;y:-14", "sine.inOut")


def collage(sh):
    """Grid of original gradient 'photos' popping in, then a slow drift."""
    cols, rows, w, h, g = 5, 3, 320, 215, 18
    x0, y0 = (1920 - (cols * w + (cols - 1) * g)) // 2, 80
    tiles = "".join('<div class="abs tl" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;border-radius:18px;overflow:hidden">%s</div>'
                    % (x0 + (i % cols) * (w + g), y0 + (i // cols) * (h + g), w, h, photo_html(i * 3 + sh.n, "pc", "width:100%;height:100%"))
                    for i in range(cols * rows))
    sh.h('<div class="abs cg" style="left:0;top:0;width:1920px;height:1080px">%s</div>' % tiles)
    n = cols * rows
    for i in range(n):
        sh.ft(".tl:nth-child(%d)" % (i + 1), 0.04 * i, 0.22, "scale:0;rotate:%d" % (-12 if i % 2 else 12), "scale:1;rotate:0", "back.out(2)")
    sh.ft(".cg", 0, sh.dur, "scale:1;x:0", "scale:1.07;x:-20", "sine.inOut")


def swap(sh):
    """Strike out the old name, drop in the new one. args: a, b."""
    a, b = sh.args["a"], sh.args["b"]
    size = fit([b], 1640, 400, cap=320)
    sa = fit([a], 1640, 400, cap=320)
    sh.h('<div class="abs big sa" style="left:0;top:%dpx;width:1920px;font-size:%dpx;color:%s">%s</div>' % (330 - sa // 2, sa, sh.fg, esc(a)))
    sh.h('<i class="bar st" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:#E5362B"></i>' % (CX - int(len(a) * sa * 0.33), 330, int(len(a) * sa * 0.66), max(14, sa // 12)))
    sh.h('<div class="abs big sb" style="left:0;top:%dpx;width:1920px;font-size:%dpx;color:%s">%s</div>' % (400 - size // 2, size, sh.acc, esc(b)))
    sh.ft(".sa", 0, 0.2, "scale:1.3;opacity:0", "scale:1;opacity:1", "power4.out")
    sh.ft(".st", 0.18, 0.2, "scaleX:0", "scaleX:1", "power3.out")
    sh.ft(".sa,.st", 0.42, 0.22, "y:0;opacity:1", "y:-260;opacity:0", "power3.in")
    sh.ft(".sb", 0.5, 0.35, "y:420;scale:.5;opacity:0", "y:0;scale:1;opacity:1", "back.out(2)")


def dots(sh):
    """A count-up and a crowd of person icons popping in one by one. args: n, label."""
    n = int(sh.args.get("n", 13))
    sh.h('<div class="abs big dn" style="left:0;top:20px;width:1920px;font-size:250px;color:%s"><span class="dv">0</span></div>' % sh.acc)
    per = [7, n - 7]
    icons = []
    for r in range(2):
        cnt_ = per[r]
        x0 = CX - (cnt_ * 190) // 2
        for c in range(cnt_):
            icons.append('<div class="abs pp pp%d" style="left:%dpx;top:%dpx;width:120px;height:160px">'
                         '<i style="position:absolute;left:30px;top:0;width:60px;height:60px;border-radius:50%%;background:%s"></i>'
                         '<i style="position:absolute;left:0;top:70px;width:120px;height:90px;border-radius:60px 60px 14px 14px;background:%s"></i></div>'
                         % (len(icons), x0 + c * 190 + 35, 330 + r * 205, sh.fg, sh.fg))
    sh.h("".join(icons))
    if sh.args.get("label"):
        kicker(sh, sh.args["label"], 745)
    ts = sh.vt(1)
    sh.cnt(".dv", 0, n, 0.1, min(1.0, sh.dur * 0.7), "i", "none")
    for i in range(n):
        sh.ft(".pp%d" % i, 0.06 + i * min(0.07, (sh.dur * 0.6) / n), 0.2, "scale:0;y:30", "scale:1;y:0", "back.out(2.5)")


def bars(sh):
    """Three growing bars with labels. args: series (label:value|...), label."""
    ser = [x.rsplit(":", 1) for x in sh.args["series"].split("|") if x]
    vmax = max(float(v) for _, v in ser)
    bw, gap = 330, 120
    x0 = CX - (len(ser) * bw + (len(ser) - 1) * gap) // 2
    base = 640
    html = []
    for i, (lab, v) in enumerate(ser):
        v = float(v)
        hh = max(14, int(430 * v / vmax))
        x = x0 + i * (bw + gap)
        val = ("$%gB" % (v / 1000)) if v >= 1000 else ("$%gM" % v)
        col = sh.acc if i == len(ser) - 1 else sh.fg
        html.append('<i class="abs br br%d" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s;transform-origin:50%% 100%%;border-radius:14px 14px 0 0"></i>' % (i, x, base - hh, bw, hh, col))
        html.append('<div class="abs big bv bv%d" style="left:%dpx;top:%dpx;width:%dpx;font-size:76px;color:%s">%s</div>' % (i, x - 40, base - hh - 92, bw + 80, sh.fg, val))
        html.append('<div class="abs big bl2 bl%d" style="left:%dpx;top:%dpx;width:%dpx;font-size:44px;color:%s">%s</div>' % (i, x - 40, base + 20, bw + 80, sh.fg, esc(lab)))
    html.append('<i class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:6px;background:%s"></i>' % (x0 - 60, base, len(ser) * bw + (len(ser) - 1) * gap + 120, sh.fg))
    sh.h("".join(html))
    if sh.args.get("label"):
        kicker(sh, sh.args["label"], 40)
    ts = sh.vt(len(ser), lo=0.15, hi=max(0.3, sh.dur - 0.9))
    for i in range(len(ser)):
        sh.ft(".br%d" % i, ts[i] * 0.8, 0.45, "scaleY:0", "scaleY:1", "power3.out")
        sh.ft(".bv%d" % i, ts[i] * 0.8 + 0.3, 0.25, "opacity:0;y:20;scale:.7", "opacity:1;y:0;scale:1", "back.out(2)")
        sh.ft(".bl%d" % i, ts[i] * 0.8, 0.25, "opacity:0;y:16", "opacity:1;y:0", "power3.out")


def headline(sh):
    """A news-style headline card with a highlighter on the key phrase. args: head, hi, tag."""
    head, hi = sh.args["head"], sh.args.get("hi", "")
    i = head.find(hi) if hi else -1
    if i >= 0:
        txt = esc(head[:i]) + '<span class="hl"><i class="hbar"></i><b>' + esc(hi) + "</b></span>" + esc(head[i + len(hi):])
    else:
        txt = esc(head)
    sh.h('<div class="card hc" style="left:230px;top:150px;width:1460px;height:520px;padding:54px 70px">'
         '<div style="font-weight:800;font-size:34px;letter-spacing:.14em;color:#E5362B;text-transform:uppercase">%s</div>'
         '<i style="display:block;margin:20px 0 26px;height:6px;background:#101014;width:100%%"></i>'
         '<div style="font-family:\'EB Garamond\',serif;font-weight:700;font-size:104px;line-height:1.05;letter-spacing:-.01em">%s</div></div>' % (esc(sh.args.get("tag", "")), txt))
    sh.ft(".hc", 0, 0.34, "y:500;rotate:-6;opacity:0", "y:0;rotate:-1.5;opacity:1", "back.out(1.5)")
    sh.ft(".hbar", 0.5, 0.45, "scaleX:0", "scaleX:1", "power3.out")
    sh.ft(".hc", 0.4, max(0.3, sh.dur - 0.4), "rotate:-1.5;x:0", "rotate:-0.5;x:-24", "sine.inOut")


def postcard(sh):
    """A social post mock-up: initials avatar, name, quote typed word by word. args: name, text, hi, tag. No platform logos."""
    a = sh.args
    text, hi = a["text"], a.get("hi", "")
    words = text.split()
    hiw = hi.split()
    pos = text.find(hi) if hi else -1
    spans, k = [], 0
    for w in words:
        k += 1
        spans.append('<span class="pwd" style="display:inline-block;margin-right:.28em">%s</span>' % esc(w))
    body = " ".join(spans)
    initials = "".join(x[0] for x in a["name"].split()[:2])
    sh.h('<div class="card pc2" style="left:260px;top:150px;width:1400px;height:480px;padding:52px 64px">'
         '<div style="display:flex;align-items:center"><i style="width:110px;height:110px;border-radius:50%%;background:linear-gradient(135deg,#2447F5,#9B5DE5);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:900;font-size:46px;font-style:normal">%s</i>'
         '<div style="margin-left:28px"><div style="font-weight:800;font-size:50px">%s</div><div style="font-weight:600;font-size:30px;color:#666;letter-spacing:.08em">%s</div></div></div>'
         '<div style="margin-top:36px;font-weight:800;font-size:66px;line-height:1.18;letter-spacing:-.01em">%s</div></div>' % (esc(initials), esc(a["name"]), esc(a.get("tag", "")), body))
    sh.ft(".pc2", 0, 0.32, "y:600;scale:.9;opacity:0", "y:0;scale:1;opacity:1", "back.out(1.4)")
    t = sh.vt(len(words), lo=0.3, hi=max(0.5, sh.dur - 0.3))
    for i in range(len(words)):
        sh.ft(".pwd:nth-of-type(%d)" % (i + 1), 0.25 + i * min(0.1, max(0.03, (sh.dur - 0.6) / len(words))), 0.18, "opacity:0;y:16", "opacity:1;y:0", "power3.out")
    if hi:
        # highlight the key phrase after it is shown: recolour its words
        first = len(text[:pos].split())
        for j in range(first, first + len(hiw)):
            sh.ft(".pwd:nth-of-type(%d)" % (j + 1), sh.dur * 0.7, 0.2, "color:#101014;backgroundColor:rgba(255,210,31,0)", "color:#101014;backgroundColor:rgba(255,210,31,1)", "power2.out")


def split(sh):
    """Two big numbers side by side. args: a, b, la, lb."""
    a = sh.args
    sh.h('<div class="abs big sp1" style="left:60px;top:170px;width:880px;font-size:400px;color:%s"><span class="sv">0</span></div>'
         '<div class="abs big sp2" style="left:980px;top:170px;width:880px;font-size:400px;color:%s">%s</div>'
         '<i class="abs sd" style="left:958px;top:190px;width:6px;height:520px;background:%s;transform-origin:50%% 0"></i>'
         '<div class="abs big sl1" style="left:60px;top:650px;width:880px;font-size:46px;color:%s">%s</div>'
         '<div class="abs big sl2" style="left:980px;top:650px;width:880px;font-size:46px;color:%s">%s</div>'
         % (sh.fg, sh.acc, esc(a["b"]), sh.fg, sh.fg, esc(a["la"]), sh.fg, esc(a["lb"])))
    sh.ft(".sp1", 0, 0.25, "x:-500;opacity:0", "x:0;opacity:1", "power4.out")
    sh.cnt(".sv", 0, int(a["a"]), 0.1, 0.5, "i", "power2.out")
    sh.ft(".sd", 0.2, 0.3, "scaleY:0", "scaleY:1", "power3.out")
    sh.ft(".sp2", 0.35, 0.3, "x:500;opacity:0;scale:1.2", "x:0;opacity:1;scale:1", "back.out(1.6)")
    sh.ft(".sl1", 0.3, 0.25, "opacity:0;y:20", "opacity:1;y:0", "power3.out")
    sh.ft(".sl2", 0.55, 0.25, "opacity:0;y:20", "opacity:1;y:0", "power3.out")


def endplate(sh):
    """Brand end plate: pulsing rings, logo disc with an R, name, handle, follow pill. args: name, handle, line."""
    a = sh.args
    sh.h('<i class="abs e1" style="left:660px;top:-20px;width:600px;height:600px;border-radius:50%%;border:6px solid %s"></i>'
         '<i class="abs e2" style="left:660px;top:-20px;width:600px;height:600px;border-radius:50%%;border:6px solid %s"></i>'
         '<div class="abs lg" style="left:760px;top:80px;width:400px;height:400px;border-radius:50%%;background:%s;display:flex;align-items:center;justify-content:center;'
         'font-weight:900;font-size:300px;color:#101014;letter-spacing:-.04em">R</div>'
         '<div class="abs big nm" style="left:0;top:520px;width:1920px;font-size:120px;color:%s">%s BRIEFS</div>'
         '<div class="abs big hd" style="left:0;top:660px;width:1920px;font-size:64px;color:%s;letter-spacing:.02em;text-transform:none">%s</div>'
         '<div class="abs big ln1" style="left:0;top:750px;width:1920px;font-size:34px;color:%s;letter-spacing:.2em;opacity:.7">%s</div>'
         % (sh.acc, sh.acc, sh.acc, sh.fg, esc(a.get("name", "REMY")), sh.acc, esc(a.get("handle", "")), sh.fg, esc(a.get("line", ""))))
    sh.ft(".lg", 0, 0.45, "scale:0;rotate:-90", "scale:1;rotate:0", "back.out(1.8)")
    sh.ft(".nm", 0.25, 0.3, "y:60;opacity:0", "y:0;opacity:1", "power4.out")
    sh.ft(".hd", 0.45, 0.3, "y:60;opacity:0", "y:0;opacity:1", "power4.out")
    sh.ft(".ln1", 0.65, 0.3, "opacity:0", "opacity:.7", "power2.out")
    sh.rep(".e1", 0.1, sh.dur - 0.1, "scale:.8;opacity:.9", "scale:2.6;opacity:0", 1.2, "power1.out")
    sh.rep(".e2", 0.7, sh.dur - 0.7, "scale:.8;opacity:.9", "scale:2.6;opacity:0", 1.2, "power1.out")
    sh.ft(".lg", 0.5, max(0.3, sh.dur - 0.5), "rotate:0;scale:1", "rotate:6;scale:1.06", "sine.inOut")


RECIPES = {f.__name__: f for f in [slam, stat, date, phone, collage, swap, dots, bars, headline, postcard, split, endplate]}
