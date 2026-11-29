#!/usr/bin/env python3
"""Motion kit for build_comp.py: timing from words.json, Shot/Scene classes, ambient background, Ken Burns,
kinetic text helpers, entry transitions, always-on word-highlighted captions, CSS and the GSAP prelude.

All times in generated JS are scene-local seconds. Every tween goes through ft(), a fromTo with
immediateRender:false whose first call per element also writes the start state at t=0, so seeking is deterministic.
"""
import html as _html
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS = json.loads((ROOT / "assets/audio/vo/words.json").read_text())
TIMING = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())
SHOTS = json.loads((ROOT / "script/shots.json").read_text())["shots"]
MAN = {i["id"]: i for i in json.loads((ROOT / "assets/MANIFEST.json").read_text())["images"]}
FILM = round(TIMING["film_duration"], 2)
INK, PAPER, HOT, CYAN, AMBER, GREEN = "#0B0F14", "#F4F1EA", "#FF5A1F", "#19D3F3", "#FFC233", "#3BE38A"


def f3(x):
    return ("%.3f" % x).rstrip("0").rstrip(".")


def esc(s):
    return _html.escape(s, quote=False)


def credit(img):
    m = MAN[img]
    a = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.get("author", "") or "")).strip()
    if len(a) > 40:
        a = a[:38].rsplit(" ", 1)[0] + "..."
    parts = [p for p in [a, m["license"], m.get("source", "")] if p and p.lower() != "unknown"]
    return "Photo: " + ", ".join(parts)


def img_src(img):
    return MAN[img]["file"]


def chars(text, cls="kc"):
    return "".join('<span class="%s">%s</span>' % (cls, "&nbsp;" if c == " " else esc(c)) for c in text)


def fit_lines(text, maxw, maxh, cap=320, k=0.43, lh=0.92):
    """Split text into 1..3 balanced lines, return (lines, font_px) with the biggest size that fits maxw x maxh."""
    ws = text.split()
    best = None
    for L in range(1, min(3, len(ws)) + 1):
        # brute-force contiguous splits, minimise longest line
        def splits(i, left):
            if left == 1:
                yield [ws[i:]]
                return
            for j in range(i + 1, len(ws) - left + 2):
                for rest in splits(j, left - 1):
                    yield [ws[i:j]] + rest
        for sp in splits(0, L):
            lines = [" ".join(x) for x in sp]
            size = min(cap, maxw / (k * max(len(x) for x in lines)), maxh / (L * lh))
            if best is None or size > best[1] + 0.5:
                best = (lines, size)
    return best[0], int(best[1])


class Shot:
    def __init__(self, scene, spec, a, b, idx):
        self.S, self.spec, self.sid, self.args = scene, spec, spec["id"], spec["args"]
        self.a, self.b, self.dur, self.i = a, b, round(b - a, 3), idx
        self.parts, self.js = [], []
        self.rng = random.Random(self.sid)
        self.abs0 = spec["t0"]
        self.sp = [w for w in WORDS if self.abs0 - 0.05 <= w["start"] < spec["t1"] - 0.05]

    # --- timing -------------------------------------------------------------------------------
    def t(self, x):
        return f3(self.a + x)

    def vt(self, n, lo=0.18, hi=None):
        """n shot-relative times synced to the n-th spoken word of the shot (evenly spaced fallback)."""
        hi = self.dur - 0.5 if hi is None else hi
        sp = self.sp
        out = []
        for i in range(n):
            if sp:
                x = sp[min(len(sp) - 1, int(i * len(sp) / n))]["start"] - self.abs0
            else:
                x = lo + i * (hi - lo) / max(1, n)
            x = min(max(x, lo), hi, lo + (i + 1) * self.dur * 0.5 / n)
            if out and x < out[-1] + 0.1:
                x = out[-1] + 0.1
            out.append(round(min(x, self.dur - 0.3), 3))
        return out

    def mid(self):
        return round(self.dur * 0.5, 3)

    # --- emit ---------------------------------------------------------------------------------
    def h(self, s):
        self.parts.append(s)

    def j(self, s):
        self.js.append(s)

    def q(self, s):
        return "#%s %s" % (self.sid, s)

    def ft(self, sel, x, d, a, b, ease="power3.out", extra=""):
        self.js.append("ft('%s',%s,%s,'%s','%s','%s','%s');" % (self.q(sel) if not sel.startswith("#") else sel, self.t(x), f3(d), a, b, ease, extra))

    def rep(self, sel, x, d, a, b, period, ease="none"):
        self.js.append("rep('%s',%s,%s,'%s','%s',%s,'%s');" % (self.q(sel) if not sel.startswith("#") else sel, self.t(x), f3(d), a, b, f3(period), ease))

    def words(self, sel, times, a, b, d=0.4, ease="back.out(1.5)"):
        self.js.append("wd('%s',%s,'%s','%s',%s,'%s');" % (self.q(sel), json.dumps([float(self.t(x)) for x in times]), a, b, f3(d), ease))

    def cnt(self, sel, a, b, x, d, fmt="c", ease="power2.out"):
        self.js.append("cnt('%s',%s,%s,%s,%s,'%s','%s');" % (self.q(sel), a, b, self.t(x), f3(d), fmt, ease))

    # --- ambient layers -----------------------------------------------------------------------
    def bg(self, img=None, scrim=0.62, kb=None, tint=None):
        """Animated base: moving gradient blobs, drifting grid, optional Ken Burns photo, rising particles, scan line."""
        r, sid, d = self.rng, self.sid, self.dur
        hot = self.i % 2 == 0
        c1, c2 = (HOT, CYAN) if hot else (CYAN, AMBER)
        h = ['<div class="bgf"></div>',
             '<div class="blob b1" style="background:radial-gradient(circle,%s55 0,transparent 62%%)"></div>' % c1,
             '<div class="blob b2" style="background:radial-gradient(circle,%s44 0,transparent 62%%)"></div>' % c2]
        if img:
            h.append('<div data-layout-allow-occlusion class="phw"><img data-layout-allow-occlusion class="ph" src="%s" alt=""></div>' % img_src(img))
            h.append('<div data-layout-allow-occlusion class="scrim" style="background:linear-gradient(90deg,rgba(11,15,20,%.2f),rgba(11,15,20,%.2f) 55%%,rgba(11,15,20,%.2f))"></div>' % (scrim + 0.12, scrim, scrim - 0.1))
        h.append('<div class="grid"></div>')
        for k in range(14):
            h.append('<i class="pt" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s"></i>' % (r.randint(40, 1880), r.randint(500, 1060), 4 + k % 3 * 2, 4 + k % 3 * 2, c1 if k % 2 else PAPER))
        h.append('<div class="scan"></div>')
        self.h("".join(h))
        a = 0.0
        self.ft(".b1", a, d, "x:-300;y:-200;scale:.9", "x:260;y:160;scale:1.25", "none")
        self.ft(".b2", a, d, "x:200;y:140;scale:1.2", "x:-300;y:-120;scale:.85", "none")
        self.ft(".grid", a, d, "x:0;y:0", "x:-192;y:-96", "none")
        for k, el in enumerate(range(14)):
            self.js.append("ft('#%s > i.pt:nth-of-type(%d)',%s,%s,'y:0;opacity:.9','y:%d;opacity:.9','none');" % (sid, k + 1, self.t(0), f3(d), -r.randint(260, 700)))
        self.rep(".scan", 0, d, "y:-20;opacity:.55", "y:1100;opacity:.55", 1.7 + (self.i % 3) * 0.3)
        if img:
            s0, s1, x0, y0, x1, y1 = (kb or (1.0, 1.22, 0, 0, 0, 0))[:6]
            self.ft(".phw", a, d, "scale:%s;x:%s;y:%s" % (s0, x0, y0), "scale:%s;x:%s;y:%s" % (s1, x1, y1), "none" if kb and kb[-1] == "lin" else "power1.inOut")

    def chrome(self, kicker=None, photo=None, src=None):
        """Kicker (typed, top left), live film timecode and shot counter (top right), credit or source line."""
        n = len(SHOTS)
        h = []
        if kicker:
            h.append('<div class="kick"><i class="kbar"></i><span>%s</span></div>' % chars(kicker))
        h.append('<div class="tcw mono"><span class="tcl">S%s/%d</span> <span class="tc">00:00.00</span></div>' % (self.sid[1:], n))
        line = credit(photo) if photo else (src or "")
        if line:
            h.append('<div class="srcl mono">%s</div>' % esc(line))
        self.h("".join(h))
        if kicker:
            self.ft(".kbar", 0.1, 0.35, "scaleX:0", "scaleX:1", "expo.out")
            self.ft(".kc", 0.2, 0.01, "opacity:0", "opacity:1", "none", "stagger:%s" % f3(min(0.035, 0.8 / max(1, len(kicker)))))
        self.ft(".srcl", 0.3, 0.4, "opacity:0;x:-40", "opacity:.85;x:0", "power3.out")
        self.js.append("cnt('%s',%s,%s,%s,%s,'tc','none');" % (self.q(".tc"), f3(self.abs0), f3(self.abs0 + self.dur), self.t(0), f3(self.dur)))

    def trans(self):
        """Entry shape transition, a different one for each of 5 shapes, 0.3 to 0.5 s."""
        k, sid = self.i % 5, self.sid
        if k == 0:
            self.h('<div data-layout-allow-occlusion class="tx" style="background:%s"></div>' % HOT)
            self.ft(".tx", 0, 0.42, "x:-1920;skewX:-12", "x:1990;skewX:-12", "power2.inOut")
        elif k == 1:
            self.h('<div data-layout-allow-occlusion class="tx" style="background:%s;clip-path:circle(150%% at 50%% 50%%)"></div>' % INK)
            self.ft(".tx", 0, 0.5, "clipPath:circle(150% at 50% 50%)", "clipPath:circle(0% at 50% 50%)", "power3.inOut")
        elif k == 2:
            self.h("".join('<div data-layout-allow-occlusion class="tx tb" style="left:%dpx;width:%dpx;background:%s"></div>' % (j * 384, 385, HOT if j % 2 else CYAN) for j in range(5)))
            self.ft(".tb", 0, 0.45, "scaleY:1;transformOrigin:50% 0%", "scaleY:0;transformOrigin:50% 0%", "power3.inOut", "stagger:.06")
        elif k == 3:
            self.h("".join('<div data-layout-allow-occlusion class="tx tb" style="top:%dpx;height:%dpx;width:1920px;background:%s"></div>' % (j * 216, 217, INK if j % 2 else HOT) for j in range(5)))
            self.ft(".tb", 0, 0.45, "scaleX:1;transformOrigin:100% 50%", "scaleX:0;transformOrigin:100% 50%", "power3.inOut", "stagger:.06")
        else:
            self.h('<div data-layout-allow-occlusion class="tx th tha" style="left:0;background:%s"></div><div data-layout-allow-occlusion class="tx th thb" style="left:960px;background:%s"></div>' % (INK, INK))
            self.ft(".tha", 0, 0.45, "x:0", "x:-960", "power4.inOut")
            self.ft(".thb", 0, 0.45, "x:0", "x:960", "power4.inOut")
            self.h('<div data-layout-allow-occlusion class="tx tline" style="background:%s;height:10px;top:535px;width:1920px"></div>' % HOT)
            self.ft(".tline", 0, 0.5, "scaleX:1;opacity:1", "scaleX:0;opacity:0", "power3.inOut")

    def headline(self, text, x, y, w, h, cap=300, color=PAPER, hot_last=True, align="left", at=0.2, drift=True):
        """Kinetic headline: each word slams in from scale 1.7 with blur-out on the VO word times, then drifts."""
        lines, px = fit_lines(text, w, h, cap)
        out, n = [], 0
        for li, ln in enumerate(lines):
            wds = ln.split()
            spans = ""
            for wd in wds:
                spans += '<span class="hw" style="%s">%s</span> ' % ("color:%s" % HOT if hot_last and li == len(lines) - 1 and len(lines) > 1 else "", esc(wd))
                n += 1
            out.append('<div class="hl" style="font-size:%dpx;height:%dpx">%s</div>' % (px, int(px * 0.92), spans.strip()))
        hid = "hb%d" % len(self.parts)
        self.h('<div class="hbl lg %s" id="%s-%s" style="left:%dpx;top:%dpx;width:%dpx;text-align:%s;color:%s">%s</div>' % (hid, self.sid, hid, x, y, w, align, color, "".join(out)))
        times = self.vt(n, lo=at)
        sel = "#%s-%s .hw" % (self.sid, hid)
        self.js.append("wd('%s',%s,'opacity:0;scale:1.8;y:46;rotation:-5;filter:blur(16px)','opacity:1;scale:1;y:0;rotation:0;filter:blur(0px)',.42,'back.out(1.5)');" % (sel, json.dumps([float(self.t(t)) for t in times])))
        if drift:
            t_end = times[-1] + 0.4
            self.ft("#%s-%s" % (self.sid, hid), t_end, max(0.3, self.dur - t_end), "x:0;scale:1", "x:-%d;scale:1.05" % (30 + 20 * (self.i % 3)), "none")
        return px, times

    def plate(self, x, y, w, h, color=INK, op=0.78, at=0.1):
        pid = "pl%d" % len(self.parts)
        self.h('<div class="pla %s" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;background:%s;opacity:%s;border-left:8px solid %s"></div>' % (pid, x, y, w, h, color, op, HOT))
        self.ft("." + pid, at, 0.5, "x:-%d;opacity:0" % (w + 100), "x:0;opacity:%s" % op, "expo.out")

    def dial(self, cx, cy, r=330, color=CYAN, at=0.2, eq=True):
        """Rotating instrument dial for the right third: dashed rings counter-rotating, sweeping arc, bouncing equalizer."""
        sz = r * 2 + 40
        c = sz / 2
        self.h(
            '<div class="dial" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx">'
            '<svg class="dr1" width="%d" height="%d" viewBox="0 0 %d %d"><circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="3" stroke-dasharray="3 17" opacity=".8"/></svg>'
            '<svg class="dr2" width="%d" height="%d" viewBox="0 0 %d %d"><circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="8" stroke-dasharray="140 70 40 70" opacity=".9"/></svg>'
            '<svg class="dr3" width="%d" height="%d" viewBox="0 0 %d %d"><circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="1 7" opacity=".6"/></svg>'
            '</div>' % (cx - c, cy - c, sz, sz, sz, sz, sz, sz, c, c, r, color, sz, sz, sz, sz, c, c, r - 46, HOT, sz, sz, sz, sz, c, c, r - 100, PAPER))
        d = self.dur
        self.ft(".dial", at, 0.7, "scale:.4;opacity:0", "scale:1;opacity:1", "expo.out")
        self.ft(".dr1", 0, d, "rotation:0", "rotation:90", "none")
        self.ft(".dr2", 0, d, "rotation:0", "rotation:-150", "none")
        self.ft(".dr3", 0, d, "rotation:0", "rotation:60", "none")
        if not eq:
            return
        bars = "".join('<i class="eq" style="left:%dpx;background:%s"></i>' % (k * 22, CYAN if k % 3 else HOT) for k in range(22))
        self.h('<div class="eqw" style="left:%dpx;top:%dpx">%s</div>' % (cx - 242, cy + r + 20, bars))
        self.js.append("eq('%s',%s,%s,%d);" % (self.q(".eq"), self.t(0.2), f3(d - 0.2), self.i * 7 + 3))

    def burst(self, cx, cy, x, color=HOT):
        """Landing burst: expanding ring plus 14 radial rays."""
        rays = "".join('<i class="ray" style="transform:rotate(%ddeg)"></i>' % (k * 360 / 14) for k in range(14))
        self.h('<div class="burst" style="left:%dpx;top:%dpx"><i class="ring" style="border-color:%s"></i><div class="rays">%s</div></div>' % (cx, cy, color, rays))
        self.ft(".ring", 0, 0.001, "opacity:0", "opacity:0", "none")
        self.ft(".ray", 0, 0.001, "opacity:0", "opacity:0", "none")
        self.ft(".ring", x, 0.7, "scale:.1;opacity:1", "scale:7;opacity:0", "expo.out")
        self.ft(".ray", x, 0.6, "scaleY:0;opacity:1", "scaleY:1;opacity:0", "power3.out")

    def flash(self, x):
        k = len(self.parts)
        self.h('<div class="flash fl%d"></div>' % k)
        self.ft(".fl%d" % k, 0, 0.001, "opacity:0", "opacity:0", "none")
        self.ft(".fl%d" % k, x, 0.2, "opacity:.5", "opacity:0", "power2.out")

    def finish(self):
        """Common endings: entry transition on top, subtle whole-frame breathing."""
        self.trans()


class Scene:
    def __init__(self, sid, t0, t1, title=""):
        self.sid, self.t0, self.t1, self.title = sid, t0, t1, title
        self.parts, self.js, self.n, self.shots = [], [], 0, []

    def L(self, t):
        return round(t - self.t0, 3)

    def shot(self, spec, nxt_t0):
        self.n += 1
        a, b = self.L(spec["t0"]), self.L(nxt_t0)
        sh = Shot(self, spec, a, b, len(self.shots))
        self.shots.append(sh)
        return sh

    def seal(self, sh):
        self.parts.append('<div id="%s" class="clip shot"%s data-start="%s" data-duration="%s" data-track-index="0">%s</div>' % (sh.sid, " data-layout-allow-occlusion" if getattr(sh, "allow_occ", False) else "", f3(sh.a), f3(sh.dur), "".join(sh.parts)))
        self.js.append("/* %s */\n%s" % (sh.sid, "\n".join(sh.js)))

    def captions(self):
        """Always-on word-highlighted caption lane from words.json (2 to 4 word phrases, bottom third)."""
        ws = [w for w in WORDS if self.t0 - 0.001 <= w["start"] < self.t1 - 0.001]
        phrases, cur = [], []
        for w in ws:
            if cur:
                prev = cur[-1]["text"]
                joined = len(" ".join(x["text"] for x in cur)) + 1 + len(w["text"])
                if len(cur) >= 4 or joined > 27 or (re.search(r"[.?!:;]$", prev) and len(cur) >= 2) or (prev.endswith(",") and len(cur) >= 3):
                    phrases.append(cur)
                    cur = []
            cur.append(w)
        if cur:
            phrases.append(cur)
        # merge a lone trailing word into the previous phrase when short
        merged = []
        for p in phrases:
            if merged and len(p) == 1 and len(merged[-1]) < 4 and len(" ".join(x["text"] for x in merged[-1] + p)) <= 27:
                merged[-1] = merged[-1] + p
            else:
                merged.append(p)
        html, js = [], []
        for k, p in enumerate(merged):
            sp = "".join('<span class="cw" id="cw%d_%d">%s</span>' % (k, i, esc(w["text"])) for i, w in enumerate(p))
            html.append('<div class="cp" id="cp%d"><div class="cpi">%s</div></div>' % (k, sp))
            s0 = max(self.L(p[0]["start"]) - 0.04, 0)
            nxt = self.L(merged[k + 1][0]["start"]) - 0.04 if k + 1 < len(merged) else self.L(self.t1)
            e_nat = self.L(p[-1]["end"]) + 0.3
            e0 = nxt if (nxt - e_nat) < 0.6 else e_nat
            e0 = min(max(e0, s0 + 0.2), nxt if k + 1 < len(merged) else self.L(self.t1))
            js.append("ft('#cp%d',%s,.12,'opacity:0;scale:.86;y:16','opacity:1;scale:1;y:0','back.out(2.2)');" % (k, f3(s0)))
            js.append("ft('#cp%d',%s,.08,'opacity:1','opacity:0','none');" % (k, f3(max(e0 - 0.08, s0 + 0.12))))
            for i, w in enumerate(p):
                ws_ = self.L(w["start"])
                we_ = self.L(p[i + 1]["start"]) if i + 1 < len(p) else max(self.L(w["end"]), ws_ + 0.2)
                we_ = max(we_, ws_ + 0.1)
                js.append("ft('#cw%d_%d',%s,.001,'color:rgba(244,241,234,.55);scale:1','color:#FF5A1F;scale:1.1','none');" % (k, i, f3(ws_)))
                js.append("ft('#cw%d_%d',%s,.1,'color:#FF5A1F;scale:1.1','color:#F4F1EA;scale:1','power2.out');" % (k, i, f3(we_)))
        self.parts.append('<div id="caps" class="clip" data-start="0" data-duration="%s" data-track-index="1" style="position:absolute;left:0;top:0;width:1920px;height:1080px">%s</div>' % (f3(self.t1 - self.t0), "".join(html)))
        self.js.append("/* captions */\n" + "\n".join(js))
        self.js.append("ft('#prog',0,%s,'scaleX:0','scaleX:1','none');" % f3(self.t1 - self.t0))
        self.parts.append('<div id="prog" class="clip" data-start="0" data-duration="%s" data-track-index="2"></div>' % f3(self.t1 - self.t0))
        return len(merged)

    def render(self):
        return (
            "<template>\n<style>" + CSS + ("#root{background:transparent}" if self.sid.startswith("caps") else "") + "</style>\n"
            + '<div id="root" data-composition-id="%s" data-width="1920" data-height="1080" data-start="0" data-duration="%s">\n' % (self.sid, f3(self.t1 - self.t0))
            + "\n".join(self.parts)
            + "\n</div>\n<script>\n" + JS_PRE + "\n".join(self.js)
            + '\nwindow.__timelines["%s"]=tl;\n</script>\n</template>\n' % self.sid
        )


CSS = """
#root{position:absolute;inset:0;background:#0B0F14;overflow:hidden;font-family:'Inter',sans-serif;color:#F4F1EA}
#root *{box-sizing:border-box}
.shot{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:#0B0F14}
.abs{position:absolute}
.lg{font-family:'League Gothic',sans-serif;font-weight:400;letter-spacing:.005em;line-height:.9;white-space:nowrap}
.mono{font-family:'IBM Plex Mono',monospace;white-space:nowrap}
.bgf{position:absolute;inset:0;background:linear-gradient(135deg,#0B0F14 0,#0f1b27 55%,#0B0F14 100%)}
.blob{position:absolute;left:260px;top:-60px;width:1400px;height:1200px;border-radius:50%}
.b2{left:700px;top:200px}
.phw{position:absolute;left:0;top:0;width:1920px;height:1080px}
.ph{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover}
.scrim{position:absolute;inset:0}
.grid{position:absolute;left:-200px;top:-200px;width:2400px;height:1500px;background-image:linear-gradient(rgba(25,211,243,.09) 2px,transparent 2px),linear-gradient(90deg,rgba(25,211,243,.09) 2px,transparent 2px);background-size:96px 96px}
.pt{position:absolute;border-radius:50%;opacity:0}
.scan{position:absolute;left:0;top:0;width:1920px;height:6px;background:linear-gradient(90deg,transparent,#19D3F3,transparent);opacity:.5}
.kick{position:absolute;left:110px;top:76px;display:flex;align-items:center;gap:18px;font-family:'IBM Plex Mono',monospace;font-size:30px;font-weight:600;letter-spacing:.14em;color:#FF5A1F;white-space:nowrap}
.kbar{display:block;width:70px;height:8px;background:#FF5A1F;transform-origin:0 50%}
.kc{display:inline-block}
.tcw{position:absolute;right:90px;top:80px;font-size:26px;color:#F4F1EA;opacity:.85;letter-spacing:.06em}
.tcl{color:#19D3F3}
.srcl{position:absolute;left:110px;top:1032px;font-size:21px;color:#F4F1EA;opacity:.85}
.tx{position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none}
.tb{height:1080px}
.th{width:960px;height:1080px}
.flash{position:absolute;inset:0;background:#fff;opacity:0}
.hbl{position:absolute}
.hl{display:block;overflow:visible}
.hw{display:inline-block;transform-origin:50% 60%;margin-right:.14em;text-shadow:0 6px 30px rgba(0,0,0,.55)}
.pla{position:absolute}
.dial{position:absolute}
.dial svg{position:absolute;left:0;top:0}
.eqw{position:absolute;width:484px;height:100px}
.eq{position:absolute;bottom:0;width:14px;height:100px;transform-origin:50% 100%}
.burst{position:absolute;width:0;height:0}
.ring{position:absolute;left:-60px;top:-60px;width:120px;height:120px;border:6px solid #FF5A1F;border-radius:50%}
.rays{position:absolute;left:0;top:0}
.ray{position:absolute;left:-3px;top:-340px;width:6px;height:340px;background:linear-gradient(#FF5A1F,transparent);transform-origin:50% 100%}
.cp{position:absolute;left:0;top:884px;width:1920px;height:116px;display:flex;justify-content:center;align-items:center;opacity:0}
.cpi{background:rgba(11,15,20,.74);padding:14px 38px 16px;border-radius:18px;font-family:'Inter',sans-serif;font-weight:700;font-size:56px;line-height:68px;white-space:nowrap;color:#F4F1EA;box-shadow:0 8px 40px rgba(0,0,0,.45)}
.cw{display:inline-block;transform-origin:50% 70%;margin:0 .2em}
.caps #root,#root.capsroot{background:transparent}
#prog{position:absolute;left:0;top:0;width:1920px;height:6px;background:#FF5A1F;transform-origin:0 50%}
.chip{position:absolute;padding:14px 22px;background:rgba(11,15,20,.8);border:2px solid #19D3F3;font-family:'IBM Plex Mono',monospace;font-size:26px;color:#F4F1EA;white-space:nowrap}
.brk{position:absolute;width:70px;height:70px;border:0 solid #FF5A1F}
"""

JS_PRE = """
const tl=gsap.timeline({paused:true});
const P=s=>{const o={};(s||'').split(';').forEach(p=>{if(!p)return;const i=p.indexOf(':');const k=p.slice(0,i).trim();const v=p.slice(i+1).trim();o[k]=/^-?\\d*\\.?\\d+$/.test(v)?parseFloat(v):v;});return o;};
const seen=new WeakMap();
const T=sel=>typeof sel==='string'?gsap.utils.toArray(sel):sel;
function ft(sel,t,d,a,b,ease,ex){const f=P(a),o=P(b),e=P(ex);const els=T(sel);els.forEach(el=>{let m=seen.get(el);if(!m){m=new Set();seen.set(el,m);}const nf={};Object.keys(f).forEach(k=>{if(!m.has(k)){m.add(k);nf[k]=f[k];}});if(Object.keys(nf).length)tl.set(el,nf,0);});
  return tl.fromTo(els,f,Object.assign({duration:d,ease:ease||'power3.out',immediateRender:false},o,e),t);}
function rep(sel,t,d,a,b,per,ease){const n=Math.max(1,Math.ceil(d/per));for(let k=0;k<n;k++){const dd=Math.min(per,d-k*per);if(dd<=0.02)break;ft(sel,t+k*per,dd,a,b,ease||'none');}}
function wd(sel,times,a,b,d,ease){T(sel).forEach((el,i)=>ft([el],times[Math.min(i,times.length-1)],d,a,b,ease));}
function eq(sel,t,d,seed){let s=seed;const r=()=>{s=(s*9301+49297)%233280;return s/233280;};T(sel).forEach((el,i)=>{let x=t;let h=.3+r()*.7;while(x<t+d-.05){const nh=.15+r()*.85;const dd=.28+r()*.3;ft([el],x,dd,'scaleY:'+h.toFixed(2),'scaleY:'+nh.toFixed(2),'sine.inOut');h=nh;x+=dd;}});}
function grid(sel,t,tot){const els=T(sel);const n=els.length;els.forEach((el,i)=>{const u=i/n;const dl=tot*(1-Math.pow(1-u,2));ft([el],t+dl,.14,'opacity:0;scale:1.5','opacity:.95;scale:1','power2.out');});}
function trace(sel,hsel,pts,L,t,d,ease){const ps=T(sel);const h=T(hsel)[0];const cum=[0];for(let i=1;i<pts.length;i++)cum.push(cum[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));
  ps.forEach(p=>{p.style.strokeDasharray=L;p.style.strokeDashoffset=L;});h.setAttribute('cx',pts[0][0]);h.setAttribute('cy',pts[0][1]);const o={u:0};
  tl.fromTo(o,{u:0},{u:1,duration:d,ease:ease,immediateRender:false,onUpdate(){const s=o.u*L;ps.forEach(p=>{p.style.strokeDashoffset=L-s;});let i=1;while(i<cum.length-1&&cum[i]<s)i++;const f=(s-cum[i-1])/Math.max(1e-6,cum[i]-cum[i-1]);h.setAttribute('cx',pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f);h.setAttribute('cy',pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f);}},t);}
const fm={i:v=>String(Math.round(v)),c:v=>Math.round(v).toLocaleString('en-US'),d1:v=>v.toFixed(1),d2:v=>v.toFixed(2),
  tc:v=>{const m=Math.floor(v/60),s=v-m*60;return String(m).padStart(2,'0')+':'+(s<10?'0':'')+s.toFixed(2);}};
function cnt(sel,a,b,t,d,fmt,ease){const els=T(sel);const o={v:a};els.forEach(el=>{el.textContent=fm[fmt](a);});
  tl.fromTo(o,{v:a},{v:b,duration:d,ease:ease||'power2.out',immediateRender:false,onUpdate(){els.forEach(el=>{el.textContent=fm[fmt](o.v);});}},t);}
"""
