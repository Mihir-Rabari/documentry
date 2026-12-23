#!/usr/bin/env python3
"""Motion kit for build_comp.py: timing from words.json, Shot/Scene classes, the documentary caption system, film
overlays (grain, vignette, flashes), CSS and the GSAP prelude. All colours come from scripts/palette.py.

All times in generated JS are scene-local seconds. Every tween goes through ft(), a fromTo with
immediateRender:false whose first call per element also writes the start state at t=0, so seeking is deterministic.
"""
import html as _html
import json
import random
import re
from pathlib import Path
from palette import INK, PAPER, ACCENT, STONE, ALERT, ALERT_INK, PARCHMENT, SCRIM_ALPHA, rgba, FONT_FACE

ROOT = Path(__file__).resolve().parent.parent
WORDS = json.loads((ROOT / "assets/audio/vo/words.json").read_text())
TIMING = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())
SHOTS = json.loads((ROOT / "script/shots.json").read_text())["shots"]
FILM = round(TIMING["film_duration"], 2)
CHAPTER_STARTS = (3, 6, 7)   # beats opened with a paper flash and a warm leak (max 3 in the film)


def f3(x):
    return ("%.3f" % x).rstrip("0").rstrip(".")


def esc(s):
    return _html.escape(s, quote=False)


def is_video(mid):
    return mid.startswith("V")


class Shot:
    def __init__(self, scene, spec, a, b, idx, prev):
        self.S, self.spec, self.sid, self.args = scene, spec, spec["id"], spec["args"]
        self.a, self.b, self.dur, self.i = a, b, round(b - a, 3), idx
        self.prev = prev
        self.vid = False
        self.parts, self.js, self.pre = [], [], []
        self.rng = random.Random(self.sid)
        self.abs0 = spec["t0"]
        self.sp = [w for w in WORDS if self.abs0 - 0.05 <= w["start"] < spec["t1"] - 0.05]

    # --- timing -------------------------------------------------------------------------------
    def t(self, x):
        return f3(self.a + x)

    def vt(self, n, lo=0.2):
        """n shot-relative times synced to spoken words of the shot (evenly spaced fallback)."""
        sp, out = self.sp, []
        for i in range(n):
            x = (sp[min(len(sp) - 1, int(i * len(sp) / n))]["start"] - self.abs0) if sp else lo + i * (self.dur - 0.2 - lo) / max(1, n)
            x = max(x, lo)
            if out and x < out[-1] + 0.06:
                x = out[-1] + 0.06
            out.append(round(min(x, max(self.dur - 0.1, lo)), 3))
        return out

    # --- emit ---------------------------------------------------------------------------------
    def h(self, s):
        self.parts.append(s)

    def q(self, s):
        return ("#%s %s" % (self.sid, s)).strip()

    def ft(self, sel, x, d, a, b, ease="power3.out", extra=""):
        self.js.append("ft('%s',%s,%s,'%s','%s','%s','%s');" % (self.q(sel), self.t(x), f3(max(d, 0.02)), a, b, ease, extra))

    def cnt(self, sel, a, b, x, d, fmt="c", ease="power2.out"):
        self.js.append("cnt('%s',%s,%s,%s,%s,'%s','%s');" % (self.q(sel), a, b, self.t(x), f3(d), fmt, ease))

    # --- real media ---------------------------------------------------------------------------
    def media(self, mid, ss=0.0, move="in", fx=50, fy=50, shift=0, zoom=0.0):
        """Full-frame graded clip or photo with one slow camera move (Ken Burns). move: in, out, l, r, none.
        A <video> may not sit inside a timed element, so clips go in an untimed wrapper placed before the shot div."""
        d, o = self.dur, "%s%% %s%%" % (f3(fx), f3(fy))
        vid = is_video(mid)
        if vid:
            el = ('<video class="mv clip" id="mv-%s" src="assets/media/%s.mp4" muted playsinline data-start="%s" data-duration="%s" '
                  'data-media-start="%s" data-hf-media-start-basis="local" data-track-index="0"></video>' % (self.sid, mid, f3(self.a), f3(d), f3(ss)))
        elif mid in PORTRAIT:   # tall photo: blurred copy fills the frame, sharp copy is contained
            el = ('<div class="mv" style="background:url(assets/media/%s.jpg) center/cover;filter:blur(38px) brightness(.55);transform:scale(1.2)"></div>'
                  '<img class="mc" src="assets/media/%s.jpg" alt="" style="object-position:%s%% %s%%">' % (mid, mid, f3(fx), f3(fy)))
        else:
            el = '<img class="mv" src="assets/media/%s.jpg" alt="" style="object-position:%s%% %s%%">' % (mid, f3(fx), f3(fy))
        wid = "mw-" + self.sid
        html = '<div class="mw" id="%s" style="transform-origin:%s">%s</div>' % (wid, o, el)
        (self.pre if vid else self.parts).append(html)
        sel = ("#" + wid) if vid else self.q(".mw")
        if vid:
            self.vid = True

        def mv(t, dd, a, b, ease="none"):
            self.js.append("ft('%s',%s,%s,'%s','%s','%s','');" % (sel, self.t(t), f3(dd), a, b, ease))
        if vid:
            sc = (base := 1.0 + zoom, base + 0.06) if move != "out" else (1.06 + zoom, 1.0 + zoom)
            if move == "none":
                sc = (1.0 + zoom, 1.0 + zoom)
            mv(0, d, "scale:%s;x:%d" % (f3(sc[0]), shift), "scale:%s;x:%d" % (f3(sc[1]), shift))
            return
        px = int(min(0.014 * 1920 * d, 70))
        if move == "in":
            mv(0, d, "scale:%s;x:%d" % (f3(1.06 + zoom), shift), "scale:%s;x:%d" % (f3(1.15 + zoom), shift))
        elif move == "out":
            mv(0, d, "scale:%s;x:%d" % (f3(1.15 + zoom), shift), "scale:%s;x:%d" % (f3(1.06 + zoom), shift))
        else:
            s_ = 1.10 + zoom
            sgn = -1 if move == "l" else 1
            mv(0, d, "scale:%s;x:%d" % (f3(s_), shift - sgn * px), "scale:%s;x:%d" % (f3(s_), shift + sgn * px))

    def dim(self, a):
        self.h('<div class="dim" style="background:%s"></div>' % rgba(INK, a))

    def lower_third(self):
        n, role = self.args.get("name"), self.args.get("role", "")
        if not n:
            return
        self.h('<div class="lt"><i class="ltr"></i><div class="ltn">%s</div><div class="ltl">%s</div></div>' % (esc(n), esc(role)))
        st = min(0.35, max(self.dur - 0.9, 0.1))
        self.ft(".lt", st, 0.3, "opacity:0;x:-24", "opacity:1;x:0", "power3.out")
        self.ft(".ltr", st, 0.35, "scaleX:0", "scaleX:1", "power3.out")
        self.ft(".lt", max(self.dur - 0.22, st + 0.4), 0.2, "opacity:1", "opacity:0", "power2.in")

    def source(self):
        if self.args.get("src"):
            self.h('<div class="src">%s</div>' % esc(self.args["src"]))
            self.ft(".src", 0.3, 0.3, "opacity:0", "opacity:1", "power2.out")

    # --- shell: transitions --------------------------------------------------------------------
    def seal_layers(self):
        """Hard cut by default (about 80% of cuts). Dip from ink on a photo after a photo, on the first shot of the film and before the end plate."""
        r = self.spec["recipe"]
        pr = self.prev["recipe"] if self.prev else None
        if self.prev is None:
            self.ft("", 0, 0.45, "opacity:0", "opacity:1", "power2.out")
        elif r == "endplate":
            self.ft("", 0, 0.35, "opacity:0", "opacity:1", "power2.out")
        elif r == "photo" and pr == "photo" and self.prev["beat"] == self.spec["beat"]:
            self.ft("", 0, 0.22, "opacity:0", "opacity:1", "power1.out")


# portrait photos (height > width) that get the blurred-backdrop treatment
PORTRAIT = {"P02", "P16", "P19"}


class Scene:
    def __init__(self, sid, t0, t1, title=""):
        self.sid, self.t0, self.t1, self.title = sid, t0, t1, title
        self.parts, self.js, self.n, self.shots = [], [], 0, []

    def L(self, t):
        return round(t - self.t0, 3)

    def shot(self, spec, nxt_t0, prev=None):
        self.n += 1
        a, b = self.L(spec["t0"]), self.L(nxt_t0)
        sh = Shot(self, spec, a, b, len(self.shots), prev)
        self.shots.append(sh)
        return sh

    def seal(self, sh):
        sh.seal_layers()
        js = sh.js
        self.parts.append("".join(sh.pre) + '<div id="%s" class="clip shot%s" data-start="%s" data-duration="%s" data-track-index="1">%s</div>' % (sh.sid, " tr" if sh.vid else "", f3(sh.a), f3(sh.dur), "".join(sh.parts)))
        self.js.append("/* %s */\n%s" % (sh.sid, "\n".join(js)))

    # --- captions --------------------------------------------------------------------------------
    def captions(self):
        """Always-on documentary captions: sentence case, at most 3 words and 22 characters per card (one line),
        bottom-third safe area, one accent keyword (the narration's *emphasis*, only on cards of 2+ words),
        gentle rise and fade synced to the words. Shifted up while a lower third is on screen."""
        ws = [dict(w) for w in WORDS]
        # Words the aligner could not time (matched false, under 0.1 s long) are stretched over the span of the
        # matched word that follows them, split by letter count, so cards never overlap (e.g. "one hundred ninety-four").
        i = 0
        while i < len(ws):
            if not ws[i].get("matched", True) and ws[i]["end"] - ws[i]["start"] < 0.1:
                j = i
                while j < len(ws) and not ws[j].get("matched", True) and ws[j]["end"] - ws[j]["start"] < 0.1:
                    j += 1
                if j < len(ws):
                    grp = ws[i:j + 1]
                    a, b = grp[0]["start"], grp[-1]["end"]
                    tot = float(sum(len(g["text"]) for g in grp))
                    t = a
                    for g in grp:
                        g["start"], t = t, t + (b - a) * len(g["text"]) / tot
                        g["end"] = t
                i = j + 1
            else:
                i += 1
        ws = [w for w in ws if self.t0 - 0.001 <= w["start"] < self.t1 - 0.001]
        lt_win = [(s["t0"], s["t1"]) for s in SHOTS if s["args"].get("name")]
        chunks, cur = [], []

        def clean(t):
            t = re.sub(r"^[\"'(]+", "", t)
            return re.sub(r"[.,;:!\"')]+$", "", t)

        for i, w in enumerate(ws):
            w = dict(w, text=clean(w["text"]))
            chars = sum(len(x["text"]) for x in cur) + len(cur)
            if cur and (len(cur) >= 3 or chars + len(w["text"]) > 22):
                chunks.append(cur)
                cur = []
            cur.append(w)
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            if re.search(r"[.?!,:;]$", ws[i]["text"]) or nxt is None or nxt["start"] - ws[i]["end"] > 0.35:
                chunks.append(cur)
                cur = []
        html, js = [], []
        for k, c in enumerate(chunks):
            used = False
            toks = []
            for w in c:
                if w.get("emph") and len(c) > 1 and not used:
                    toks.append('<b class="kw">%s</b>' % esc(w["text"]))
                    used = True
                else:
                    toks.append(esc(w["text"]))
            s0 = max(self.L(c[0]["start"]) - 0.04, 0)
            up = any(a <= c[0]["start"] < b for a, b in lt_win)
            html.append('<div class="cp%s" id="cp%d">%s</div>' % (" up" if up else "", k, " ".join(toks)))
            nxt0 = self.L(chunks[k + 1][0]["start"]) - 0.04 if k + 1 < len(chunks) else None
            e0 = self.L(c[-1]["end"]) + 0.2
            if nxt0 is not None:
                e0 = min(e0, nxt0)
            if nxt0 is None:
                e0 = max(e0, s0 + 0.3)
            js.append("ft('#cp%d',%s,.18,'opacity:0;y:14','opacity:1;y:0','power3.out');" % (k, f3(s0)))
            if used:
                pass
            js.append("ft('#cp%d',%s,.12,'opacity:1','opacity:0','power1.in');" % (k, f3(max(e0 - 0.12, s0 + 0.1))))
        self.parts.append('<div id="scrim" class="clip" data-start="0" data-duration="%s" data-track-index="0" data-layout-allow-occlusion></div>' % f3(self.t1 - self.t0))
        self.parts.append('<div id="caps" class="clip" data-start="0" data-duration="%s" data-track-index="1">%s</div>' % (f3(self.t1 - self.t0), "".join(html)))
        self.js.append("/* captions */\n" + "\n".join(js))
        return len(chunks)

    # --- film overlays (grain, vignette, chapter flashes, end dip) -------------------------------
    def overlays(self, beat_starts):
        parts = ['<div id="vig" data-layout-allow-occlusion></div>', '<div id="grain" data-layout-allow-occlusion></div>']
        js = []
        js.append("{let s=7;const D=%s;for(let t=0;t<D;t+=1/12){s=(s*9301+49297)%%233280;const x=-Math.round(s/233280*256);s=(s*9301+49297)%%233280;const y=-Math.round(s/233280*256);tl.set('#grain',{x:x,y:y},t);}}" % f3(self.t1 - self.t0))
        for i, b0 in enumerate(beat_starts):
            parts.append('<div class="flash" id="fl%d" data-layout-allow-occlusion></div><div class="leak" id="lk%d" data-layout-allow-occlusion></div>' % (i, i))
            js.append("ft('#fl%d',0,.01,'opacity:0','opacity:0','none');ft('#lk%d',0,.01,'opacity:0','opacity:0','none');" % (i, i))
            js.append("ft('#fl%d',%s,.1,'opacity:.7','opacity:0','power2.out');" % (i, f3(b0)))
            js.append("ft('#lk%d',%s,.9,'opacity:.55;x:-200','opacity:0;x:200','power1.out');" % (i, f3(b0)))
        self.parts.append('<div id="fx" class="clip" data-start="0" data-duration="%s" data-track-index="0">%s</div>' % (f3(self.t1 - self.t0), "".join(parts)))
        self.js.append("/* overlays */\n" + "\n".join(js))

    def render(self):
        overlay = self.sid.startswith("caps") or self.sid == "fx"
        return (
            "<template>\n<style>" + CSS + ("#root{background:transparent}" if overlay else "") + "</style>\n"
            + '<div id="root" data-composition-id="%s" data-width="1920" data-height="1080" data-start="0" data-duration="%s">\n' % (self.sid, f3(self.t1 - self.t0))
            + "\n".join(self.parts)
            + "\n</div>\n<script>\n" + JS_PRE + "\n".join(self.js)
            + '\nwindow.__timelines["%s"]=tl;\n</script>\n</template>\n' % self.sid
        )


CSS = (FONT_FACE + """
#root{position:absolute;inset:0;background:__INK__;overflow:hidden;font-family:'Inter',sans-serif;color:__PAPER__}
#root *{box-sizing:border-box}
.shot{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:__INK__}
.shot.tr{background:transparent}
.mw{position:absolute;left:0;top:0;width:1920px;height:1080px}
.mv,.mc{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover}
.mc{object-fit:contain}
.dim{position:absolute;left:0;top:0;width:1920px;height:1080px}
.abs{position:absolute}
.c{position:absolute;left:0;width:1920px;text-align:center}
.kick{font-family:'Poppins',sans-serif;font-weight:500;font-size:35px;letter-spacing:.16em;text-transform:uppercase;color:__ACCENT__;text-shadow:0 2px 14px __INKS__}
.num{font-family:'Poppins',sans-serif;font-weight:600;color:__PAPER__;line-height:1;text-shadow:0 4px 30px __INKS__;white-space:nowrap}
.rule{position:absolute;height:3px;background:__ACCENT__;transform-origin:0 50%}
.src{position:absolute;left:154px;top:1004px;font-family:'Inter',sans-serif;font-weight:400;font-size:24px;letter-spacing:.02em;color:__STONE__}
.lt{position:absolute;left:128px;top:586px;padding:20px 120px 18px 26px;background:linear-gradient(90deg,__INK55__ 0,__INK55__ 60%,__INK0__ 100%)}
.ltr{display:block;width:72px;height:3px;background:__ACCENT__;transform-origin:0 50%;margin-bottom:14px}
.ltn{font-family:'Poppins',sans-serif;font-weight:600;font-size:41px;line-height:1.1;color:__PAPER__;text-shadow:0 2px 14px __INKS__}
.ltl{font-family:'Inter',sans-serif;font-weight:400;font-size:26px;margin-top:6px;color:__STONE__;text-shadow:0 2px 12px __INKS__}
.serif{font-family:'Playfair Display',serif}
#scrim{position:absolute;left:0;top:0;width:1920px;height:1080px;background:linear-gradient(to bottom,__INK0__ 0,__INK0__ 59%,__SCR35__ 66%,__SCR__ 72%,__SCR__ 100%)}
.cp{position:absolute;left:154px;width:1612px;bottom:173px;text-align:center;font-family:'Poppins',sans-serif;font-weight:600;font-size:54px;line-height:1.2;color:__PAPER__;opacity:0;white-space:nowrap;text-shadow:0 2px 14px __INKS__}
.cp.up{bottom:240px}
.cp .kw{color:__ACCENT__;font-size:73px;line-height:1;font-weight:600}
#vig{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(ellipse at 50% 45%,__INK0__ 55%,__VIG__ 100%)}
#grain{position:absolute;left:0;top:0;width:2400px;height:1400px;background:url('assets/media/grain.png');background-size:256px 256px;opacity:.10;mix-blend-mode:overlay}
.flash{position:absolute;left:0;top:0;width:1920px;height:1080px;background:__PAPER__;opacity:0}
.leak{position:absolute;left:-200px;top:0;width:2300px;height:1080px;opacity:0;background:linear-gradient(100deg,__ACC0__ 20%,__ACC55__ 45%,__PAP35__ 60%,__PAP0__ 80%);mix-blend-mode:screen}
""")
TOKENS = {"__INKS__": rgba(INK, .65), "__INK__": INK, "__PAPER__": PAPER, "__ACCENT__": ACCENT, "__STONE__": STONE, "__ALERT__": ALERT, "__ALERTINK__": ALERT_INK,
          "__PARCH__": PARCHMENT, "__ACCENT45__": rgba(ACCENT, .45), "__ALERT25__": rgba(ALERT, .28), "__INK62__": rgba(INK, .62), "__INK0__": rgba(INK, 0), "__ACC0__": rgba(ACCENT, 0), "__ACC55__": rgba(ACCENT, .55), "__PAP35__": rgba(PAPER, .35), "__PAP0__": rgba(PAPER, 0), "__INK55__": rgba(INK, .55),
          "__SCR35__": rgba(INK, SCRIM_ALPHA * .5), "__SCR__": rgba(INK, SCRIM_ALPHA), "__VIG__": rgba(INK, .5)}
def _tokens(x):
    for k, v in TOKENS.items():
        x = x.replace(k, v)
    return x


CSS = _tokens(CSS)


def add_css(extra):
    """Append recipe CSS (palette tokens __INK__ etc. are substituted)."""
    global CSS
    CSS += _tokens(extra)


JS_PRE = """
const tl=gsap.timeline({paused:true});
const P=s=>{const o={};(s||'').split(';').forEach(p=>{if(!p)return;const i=p.indexOf(':');const k=p.slice(0,i).trim();const v=p.slice(i+1).trim();o[k]=/^-?\\d*\\.?\\d+$/.test(v)?parseFloat(v):v;});return o;};
const seen=new WeakMap();
const T=sel=>typeof sel==='string'?gsap.utils.toArray(sel):sel;
function ft(sel,t,d,a,b,ease,ex){const f=P(a),o=P(b),e=P(ex);const els=T(sel);els.forEach(el=>{let m=seen.get(el);if(!m){m=new Set();seen.set(el,m);}const nf={};Object.keys(f).forEach(k=>{if(!m.has(k)){m.add(k);nf[k]=f[k];}});if(Object.keys(nf).length)tl.set(el,nf,0);});
  return tl.fromTo(els,f,Object.assign({duration:d,ease:ease||'power3.out',immediateRender:false},o,e),t);}
const fm={i:v=>String(Math.round(v)),c:v=>Math.round(v).toLocaleString('en-US')};
function cnt(sel,a,b,t,d,fmt,ease){const els=T(sel);const o={v:a};els.forEach(el=>{el.textContent=fm[fmt](a);});
  tl.fromTo(o,{v:a},{v:b,duration:d,ease:ease||'power2.out',immediateRender:false,onUpdate(){els.forEach(el=>{el.textContent=fm[fmt](o.v);});}},t);}

"""
