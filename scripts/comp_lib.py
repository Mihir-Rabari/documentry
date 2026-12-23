#!/usr/bin/env python3
"""Motion kit for build_comp.py: timing from words.json, Shot/Scene classes, the documentary caption system, film
overlays (grain, vignette, flashes), CSS and the GSAP prelude. All colours come from scripts/palette.py.

All times in generated JS are scene-local seconds. Every tween goes through ft(), a fromTo with
immediateRender:false whose first call per element also writes the start state at t=0, so seeking is deterministic.
"""
import html as _html
from contextlib import contextmanager
import json
import random
import re
from pathlib import Path
from palette import INK, PAPER, ACCENT, STONE, ALERT, ALERT_INK, PARCHMENT, SCRIM_ALPHA, CAPTION, WHITE, PALEPAPER, NAVY, rgba, FONT_FACE

ROOT = Path(__file__).resolve().parent.parent
WORDS = json.loads((ROOT / "assets/audio/vo/words.json").read_text())
TIMING = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())
SHOTS = json.loads((ROOT / "script/shots.json").read_text())["shots"]
FILM = round(TIMING["film_duration"], 2)
FPS = 30
F = 1 / FPS
DISSOLVE = 8 * F          # frames of a dissolve (the incoming shot fades in over the outgoing one)
WHIP = 4 * F              # whip or zoom: 4 frames out on the outgoing shot, 4 frames in on the incoming one
GLITCH_X = [-14, 12, -9, 14, -6, 0]   # deterministic jitter table, one entry per frame


def fr(t):
    return round(t * FPS) / FPS


def f3(x):
    return ("%.3f" % x).rstrip("0").rstrip(".")


def esc(s):
    return _html.escape(s, quote=False)


def is_video(mid):
    return mid.startswith("V")


class Shot:
    def __init__(self, scene, spec, a, b, idx, prev, nxt=None):
        self.S, self.spec, self.sid, self.args = scene, spec, spec["id"], spec["args"]
        self.a, self.b, self.dur, self.i = a, b, round(b - a, 3), idx
        self.prev, self.nxt = prev, nxt
        self.span = round(spec.get("span_t1", spec["t1"]) - spec["t0"], 3)     # text overlay length (a text card outlives its first picture)
        self.ext = DISSOLVE if (nxt and nxt.get("tr") == "dissolve") else 0.0   # outgoing shot stays under a dissolve
        self.vid = False
        self.mx = False
        self.parts, self.js, self.pre = [], [], []
        self.op, self.oj = [], []
        self.rng = random.Random(self.sid)
        self.abs0 = spec["t0"]
        self.sp = [w for w in WORDS if self.abs0 - 0.05 <= w["start"] < spec.get("span_t1", spec["t1"]) - 0.05]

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

    def fg(self, sel, x, d, a, b, ease="power3.out", extra=""):
        """Same as ft with a selector that is not prefixed by the shot id (media wrappers)."""
        self.js.append("ft('%s',%s,%s,'%s','%s','%s','%s');" % (sel, self.t(x), f3(max(d, 0.02)), a, b, ease, extra))

    def st(self, sel, x, props, glob=False):
        """Hard set (0 frames, no tween) at shot time x."""
        self.js.append("st('%s',%s,'%s');" % (sel if glob else self.q(sel), self.t(x), props))

    def cnt(self, sel, a, b, x, d, fmt="c", ease="power2.out"):
        self.js.append("cnt('%s',%s,%s,%s,%s,'%s','%s');" % (self.q(sel), a, b, self.t(x), f3(d), fmt, ease))

    @contextmanager
    def over(self):
        """Emit into the text overlay of this shot: a separate element with the same start that lives for the whole text
        card (span), so the text stays while the picture underneath cuts."""
        saved = (self.parts, self.js, self.sid, self.dur)
        self.parts, self.js, self.sid, self.dur = self.op, self.oj, self.sid + "o", self.span
        try:
            yield
        finally:
            self.parts, self.js, self.sid, self.dur = saved

    # --- real media ---------------------------------------------------------------------------
    def media(self, mid, ss=0.0, move="in", fx=50, fy=50, shift=0, zoom=0.0):
        """Full-frame graded clip or photo with one continuous camera move (+4.5% scale per second, ease none; pans 2.5% of the
        width per second). move: in, out, l, r, none. A <video> may not sit inside a timed element, so clips go in an untimed
        wrapper placed before the shot div. The inner .mx wrapper carries transitions (whip, zoom, glitch)."""
        d, o = self.dur, "%s%% %s%%" % (f3(fx), f3(fy))
        vid = is_video(mid)
        self.mx = True
        if vid:
            el = ('<video class="mv clip" id="mv-%s" src="assets/media/%s.mp4" muted playsinline data-start="%s" data-duration="%s" '
                  'data-media-start="%s" data-hf-media-start-basis="local" data-track-index="0"></video>' % (self.sid, mid, f3(self.a), f3(d + self.ext), f3(ss)))
        elif mid in PORTRAIT:   # tall photo: blurred copy fills the frame, sharp copy is contained
            el = ('<div class="mv" style="background:url(assets/media/%s.jpg) center/cover;filter:blur(38px) brightness(.55);transform:scale(1.2)"></div>'
                  '<img class="mc" src="assets/media/%s.jpg" alt="" style="object-position:%s%% %s%%">' % (mid, mid, f3(fx), f3(fy)))
        else:
            el = '<img class="mv" src="assets/media/%s.jpg" alt="" style="object-position:%s%% %s%%">' % (mid, f3(fx), f3(fy))
        wid = "mw-" + self.sid
        html = '<div class="mw" id="%s" style="transform-origin:%s"><div class="mx" id="mx-%s">%s</div></div>' % (wid, o, self.sid, el)
        (self.pre if vid else self.parts).append(html)
        sel = ("#" + wid) if vid else self.q(".mw")
        if vid:
            self.vid = True

        def mv(t, dd, a, b, ease="none"):
            self.js.append("ft('%s',%s,%s,'%s','%s','%s','');" % (sel, self.t(t), f3(dd), a, b, ease))
        grow = 0.045 * d
        base = (1.0 if vid else 1.06) + zoom
        if move == "none":
            sc = (base, base)
        elif move == "out":
            sc = (base + grow, base)
        else:
            sc = (base, base + grow)
        if move in ("l", "r"):
            base = (1.0 if vid else 1.0) + 0.08 + zoom
            px = min(0.025 * 1920 * d, 110)
            sgn = -1 if move == "l" else 1
            mv(0, d, "scale:%s;x:%d" % (f3(base), shift - sgn * px / 2), "scale:%s;x:%d" % (f3(base), shift + sgn * px / 2))
        else:
            mv(0, d, "scale:%s;x:%d" % (f3(sc[0]), shift), "scale:%s;x:%d" % (f3(sc[1]), shift))

    def dim(self, a):
        self.h('<div class="dim" style="background:%s"></div>' % rgba(INK, a))

    def lower_third(self):
        """Det5 lower third: name 60 px (white, glow) and role 40 px in azure at x=104, y=810; hard in on the cut, 36 to 60 frames, hard out."""
        n, role = self.args.get("name"), self.args.get("role", "")
        if not n:
            return
        self.h('<div class="lt"><div class="ltn">%s</div><div class="ltl">%s</div></div>' % (esc(n), esc(role)))
        st = 2 * F
        hold = min(54 * F, max(self.dur - st - 3 * F, 36 * F))
        self.st(".lt", st, "opacity:1")
        self.st(".lt", min(st + hold, self.dur), "opacity:0")

    def source(self):
        if self.args.get("src"):
            self.h('<div class="src">%s</div>' % esc(self.args["src"]))
            self.st(".src", 0.3, "opacity:1")

    # --- shell: transitions --------------------------------------------------------------------
    def seal_layers(self):
        """Transition into this shot (spec["tr"], planned in shots.py) and out of it (the next shot's whip or zoom)."""
        tr = self.spec.get("tr", "hard")
        nxt = self.nxt.get("tr") if self.nxt else None
        mx = "#mx-" + self.sid
        if tr == "open":
            self.ft("", 0, 0.3, "opacity:0", "opacity:1", "power2.out")
        elif tr == "dip" and self.spec["recipe"] == "endplate":
            self.ft("", 0, 0.35, "opacity:0", "opacity:1", "power2.out")
        elif tr == "dissolve":
            self.ft("", 0, DISSOLVE, "opacity:0", "opacity:1", "none")
            if self.vid:
                self.fg("#mw-" + self.sid, 0, DISSOLVE, "opacity:0", "opacity:1", "none")
        elif tr in ("whip", "zoom") and self.mx:
            x = "x:-260;" if tr == "whip" else ""
            sc = "1.2" if tr == "whip" else "1.35"
            self.fg(mx, 0, WHIP, "scale:%s;%sfilter:blur(28px)" % (sc, x), "scale:1;x:0;filter:blur(0px)", "power1.out")
        elif tr == "glitch" and self.mx:
            for k, gx in enumerate(GLITCH_X):
                self.st(mx, k * F, "x:%d" % gx, glob=True)
        if nxt in ("whip", "zoom") and self.mx and self.dur > 2 * WHIP + F:
            x = "x:260;" if nxt == "whip" else ""
            sc = "1.2" if nxt == "whip" else "1.35"
            self.fg(mx, self.dur - WHIP, WHIP, "scale:1;x:0;filter:blur(0px)", "scale:%s;%sfilter:blur(28px)" % (sc, x), "power1.in")


# portrait photos (height > width) that get the blurred-backdrop treatment
PORTRAIT = {"P02", "P16", "P19"}


class Scene:
    def __init__(self, sid, t0, t1, title=""):
        self.sid, self.t0, self.t1, self.title = sid, t0, t1, title
        self.parts, self.js, self.n, self.shots, self.ovs = [], [], 0, [], []

    def L(self, t):
        return round(t - self.t0, 3)

    def shot(self, spec, nxt_t0, prev=None, nxt=None):
        self.n += 1
        a, b = self.L(spec["t0"]), self.L(nxt_t0)
        sh = Shot(self, spec, a, b, len(self.shots), prev, nxt)
        self.shots.append(sh)
        return sh

    def seal(self, sh):
        sh.seal_layers()
        tr = 1 + (len(self.shots) - 1) % 2     # alternate tracks so a dissolve (two shots at once) never shares one
        self.parts.append("".join(sh.pre) + '<div id="%s" class="clip shot%s" data-start="%s" data-duration="%s" data-track-index="%d">%s</div>' % (sh.sid, " tr" if sh.vid else "", f3(sh.a), f3(sh.dur + sh.ext), tr, "".join(sh.parts)))
        self.js.append("/* %s */\n%s" % (sh.sid, "\n".join(sh.js)))
        if sh.op:
            self.ovs.append('<div id="%so" class="clip ov" data-start="%s" data-duration="%s" data-track-index="3">%s</div>' % (sh.sid, f3(sh.a), f3(sh.span), "".join(sh.op)))
            self.js.append("/* %so */\n%s" % (sh.sid, "\n".join(sh.oj)))

    # --- captions --------------------------------------------------------------------------------
    def captions(self):
        """Narration captions, measured on the references (STYLE_ANALYSIS_V4 S1): Poppins 500 46 px, lowercase, white, text centre at
        91% of the frame height, 1 to 3 words per card (mean about 2), phrase boundaries at punctuation, hard swap (0 frames in, 0 frames
        out), each card set on the frame before its first word. One azure keyword at most, on cards of 2+ words."""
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
        chunks = caption_chunks(ws)
        html, js = [], []
        on_t = [fr(c[0]["start"]) - F for c in chunks]
        # Cards that carry the narration words themselves (hero keyword, line card, typed quote, blocks, headline) replace the
        # caption while they are on screen, as in the references (Dgm3 and DgpS never show a caption under a composed card).
        sj = json.loads((ROOT / "script/shots.json").read_text())["shots"]
        quiet = [(x["t0"], max(x["t1"], x.get("span_t1", 0))) for x in sj if x["recipe"] in ("hero", "linecard", "typed", "blocks", "doc", "date", "split", "dots", "bars") or (x["recipe"] == "stat" and x["args"].get("num"))]
        # Cards with a numeral or date replace the caption for their whole life: the spoken form ("april ninth", "five hundred",
        # "users later") never stacks under the written one ("April 9", "$62,500", "1B USERS").
        echo = [(a, b, ws_) for a, b, ws_ in (_echo(x) for x in sj) if ws_]
        for k, c in enumerate(chunks):
            if any(a - 0.001 <= on_t[k] + F < b - 0.001 for a, b in quiet):
                continue
            if any(a - 0.001 <= on_t[k] + F < b - 0.001 and (set(_norm(w["text"]) for w in c) - STOPW) <= ws_ and (set(_norm(w["text"]) for w in c) & ws_) for a, b, ws_ in echo):
                continue   # every word of the card is already on screen as a lower third, kicker or numeral
            used = False
            toks = []
            for w in c:
                if w.get("emph") and len(c) > 1 and not used:
                    toks.append('<b class="kw">%s</b>' % esc(w["text"]))
                    used = True
                else:
                    toks.append(esc(w["text"]))
            html.append('<div class="cp" id="cp%d">%s</div>' % (k, " ".join(toks)))
            s0 = max(self.L(on_t[k]), 0)
            if k + 1 < len(chunks) and chunks[k + 1][0]["start"] - c[-1]["end"] < 0.5:
                e0 = self.L(on_t[k + 1])              # hard swap: the next card replaces this one on the same frame
            else:
                e0 = self.L(fr(c[-1]["end"] + 0.3))   # a pause: the card stays a moment, then goes
            for a, b in quiet:
                if on_t[k] < a < on_t[k] + 3:
                    e0 = min(e0, self.L(a))
            js.append("st('#cp%d',%s,'opacity:1');st('#cp%d',%s,'opacity:0');" % (k, f3(s0), k, f3(max(e0, s0 + F))))
        self.parts.append('<div id="scrim" class="clip" data-start="0" data-duration="%s" data-track-index="0" data-layout-allow-occlusion></div>' % f3(self.t1 - self.t0))
        self.parts.append('<div id="caps" class="clip" data-start="0" data-duration="%s" data-track-index="1">%s</div>' % (f3(self.t1 - self.t0), "".join(html)))
        for a, b in quiet:   # no bottom gradient under a composed card (it greys out paper cards)
            if a < self.t1 and b > self.t0:
                js.append("st('#scrim',%s,'opacity:0');st('#scrim',%s,'opacity:1');" % (f3(max(self.L(a), 0)), f3(min(self.L(b), self.t1 - self.t0))))
        self.js.append("/* captions */\n" + "\n".join(js))
        return len(chunks)

    # --- film overlays (grain, vignette, flashes, dips, glitch strips) -----------------------------
    def overlays(self, shots):
        """Always-on vignette and grain, plus the flash, dip and glitch transitions planned in shots.json (E4, E5), set per frame."""
        parts = ['<div id="vig" data-layout-allow-occlusion></div>', '<div id="grain" data-layout-allow-occlusion></div>',
                 '<div id="flash" data-layout-allow-occlusion></div>', '<div id="dip" data-layout-allow-occlusion></div>']
        for g in range(3):
            parts.append('<i class="gl" id="gl%d" data-layout-allow-occlusion></i>' % g)
        js = []
        js.append("{let s=7;const D=%s;for(let t=0;t<D;t+=1/12){s=(s*9301+49297)%%233280;const x=-Math.round(s/233280*256);s=(s*9301+49297)%%233280;const y=-Math.round(s/233280*256);tl.set('#grain',{x:x,y:y},t);}}" % f3(self.t1 - self.t0))
        js.append("tl.set('#flash',{opacity:0},0);tl.set('#dip',{opacity:0},0);tl.set('.gl',{opacity:0},0);")
        for s in shots:
            t, k = s["t0"], s.get("tr")
            if k == "flash":      # 2 frames of paper at 70%, centred on the cut
                js.append("tl.set('#flash',{opacity:.7},%s);tl.set('#flash',{opacity:0},%s);" % (f3(t - F), f3(t + F)))
            elif k == "dip" and s["recipe"] != "endplate":   # 3 frames of ink centred on the cut
                js.append("tl.set('#dip',{opacity:1},%s);tl.set('#dip',{opacity:0},%s);" % (f3(t - 1.5 * F), f3(t + 1.5 * F)))
            elif k == "glitch":   # 5 frames: three tinted strips jump about
                rg = random.Random(s["id"])
                for f in range(5):
                    for g in range(3):
                        js.append("tl.set('#gl%d',{opacity:.55,y:%d,x:%d,height:%d},%s);" % (g, rg.randrange(60, 1000), rg.choice([-1, 1]) * rg.randrange(10, 60), rg.choice([14, 26, 48]), f3(t + (f - 0.5) * F)))
                js.append("tl.set('.gl',{opacity:0},%s);" % f3(t + 4.5 * F))
        self.parts.append('<div id="fx" class="clip" data-start="0" data-duration="%s" data-track-index="0">%s</div>' % (f3(self.t1 - self.t0), "".join(parts)))
        self.js.append("/* overlays */\n" + "\n".join(js))

    def render(self):
        overlay = self.sid.startswith("caps") or self.sid == "fx"
        return (
            "<template>\n<style>" + CSS + ("#root{background:transparent}" if overlay else "") + "</style>\n"
            + '<div id="root" data-composition-id="%s" data-width="1920" data-height="1080" data-start="0" data-duration="%s">\n' % (self.sid, f3(self.t1 - self.t0))
            + "\n".join(self.parts + self.ovs)
            + "\n</div>\n<script>\n" + JS_PRE + "\n".join(self.js)
            + '\nwindow.__timelines["%s"]=tl;\n</script>\n</template>\n' % self.sid
        )


FUNC_WORDS = {"a", "an", "the", "of", "to", "in", "on", "for", "and", "but", "so", "it", "its", "is", "was", "that", "with", "at", "by", "as", "their", "his", "her"}


STOPW = {"a", "an", "and", "the", "of", "to", "in"}
NUMW = {"1": "one", "2": "two", "10": "ten", "13": "thirteen", "16": "sixteen", "30": "thirty", "100": "hundred"}


def _norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def _echo(x):
    """(start, end, words) of text a shot puts on screen that repeats narration: a lower third (name, role) or a numeral card
    (prefix, number, suffix). Kicker words are not included, they are not narration."""
    a, r = x["args"], x["recipe"]
    ws = set()
    if a.get("name") and r != "endplate":
        ws |= {_norm(t) for t in (a["name"] + " " + a.get("role", "")).split()}
        return x["t0"] + 2 * F, min(x["t0"] + 2 * F + 54 * F, x["t1"]), ws - {""}
    if r == "stat" and a.get("num"):
        n = str(int(float(a["num"])))
        ws |= {NUMW.get(n, n)} | {{"m": "million", "b": "billion"}.get(_norm(t), _norm(t)) for t in (a.get("prefix", "") + " " + a.get("suffix", "")).split()}
        if "$" in a.get("prefix", ""):
            ws |= {"dollars"}
        return x["t0"], max(x["t1"], x.get("span_t1", 0)), ws - {""}
    return 0, 0, set()


def caption_chunks(ws):
    """1 to 3 words per card at syntax boundaries: punctuation and pauses end a phrase, longer phrases split 2+2, 2+3, 2+2+2, 2+2+3.
    A function word is never left at the end of a card when it can start the next one."""
    def clean(t):
        t = re.sub(r"^[\"'(]+", "", t)
        return re.sub(r"[.,;:!?\"')]+$", "", t)
    phrases, cur = [], []
    for i, w in enumerate(ws):
        cur.append(dict(w, text=clean(w["text"])))
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        if re.search(r"[.?!,:;]$", w["text"]) or nxt is None or nxt["start"] - w["end"] > 0.35:
            phrases.append(cur)
            cur = []
    out = []
    for ph in phrases:
        n = len(ph)
        sizes = {1: [1], 2: [2], 3: [1, 2], 4: [2, 2], 5: [2, 3], 6: [2, 2, 2], 7: [2, 2, 3], 8: [2, 2, 2, 2], 9: [2, 2, 2, 3]}.get(n, [2] * (n // 2) + [n % 2] if n % 2 else [2] * (n // 2))
        if n == 3 and ph[0]["text"].lower() not in FUNC_WORDS and len(" ".join(x["text"] for x in ph)) <= 13:
            sizes = [3]
        if n == 3 and ph[-1]["text"].lower() in FUNC_WORDS:
            sizes = [2, 1] if ph[1]["text"].lower() not in FUNC_WORDS else [1, 2]
        k = 0
        for z in sizes:
            out.append(ph[k:k + z])
            k += z
    # keep each card on one line (about 24 characters)
    fin = []
    for c in out:
        if len(c) > 1 and len(" ".join(x["text"] for x in c)) > 26:
            fin += [c[:len(c) // 2], c[len(c) // 2:]]
        else:
            fin.append(c)
    return fin


CSS = (FONT_FACE + """
#root{position:absolute;inset:0;background:__INK__;overflow:hidden;font-family:'Inter',sans-serif;color:__PAPER__}
#root *{box-sizing:border-box}
.shot{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:__INK__}
.shot.tr{background:transparent}
.mw,.mx{position:absolute;left:0;top:0;width:1920px;height:1080px}
.mv,.mc{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover}
.mc{object-fit:contain}
.dim{position:absolute;left:0;top:0;width:1920px;height:1080px}
.abs{position:absolute}
.c{position:absolute;left:0;width:1920px;text-align:center}
.kick{font-family:'Poppins',sans-serif;font-weight:600;font-size:46px;letter-spacing:.16em;text-transform:uppercase;color:__CAP__;text-shadow:0 2px 14px __INKS__,0 0 3px __INKS__}
.num{font-family:'Poppins',sans-serif;font-weight:600;color:__PAPER__;line-height:1;text-shadow:0 4px 30px __INKS__;white-space:nowrap}
.rule{position:absolute;height:3px;background:__ACCENT__;transform-origin:0 50%}
.src{position:absolute;left:104px;top:896px;opacity:0;font-family:'Inter',sans-serif;font-weight:500;font-size:34px;letter-spacing:.02em;color:__STONE__;text-shadow:0 2px 14px __INKS__}
.lt{position:absolute;left:0;top:796px;opacity:0;padding:14px 220px 14px 104px;background:linear-gradient(90deg,__INK62__ 0,__INK62__ 65%,__INK0__ 100%)}
.ltn{font-family:'Poppins',sans-serif;font-weight:600;font-size:60px;line-height:1.1;color:__CAP__;text-shadow:0 0 18px rgba(255,255,255,.28),0 2px 14px __INKS__}
.ltl{font-family:'Poppins',sans-serif;font-weight:600;font-size:42px;line-height:1.2;margin-top:2px;color:__CAP__;text-shadow:0 2px 14px __INKS__}
.serif{font-family:'Playfair Display',serif}
#scrim{position:absolute;left:0;top:0;width:1920px;height:1080px;background:linear-gradient(to bottom,__INK0__ 0,__INK0__ 80%,__SCR__ 88%,__SCR__ 100%)}
.cp{position:absolute;left:0;top:956px;width:1920px;text-align:center;font-family:'Poppins',sans-serif;font-weight:500;font-size:46px;line-height:1.1;letter-spacing:-.01em;text-transform:lowercase;color:__CAP__;opacity:0;white-space:nowrap;text-shadow:0 2px 24px rgba(12,16,22,.35)}
.cp .kw{color:__ACCENT__;font-weight:500}
#vig{position:absolute;left:0;top:0;width:1920px;height:1080px;background:radial-gradient(ellipse at 50% 45%,__INK0__ 55%,__VIG__ 100%)}
#grain{position:absolute;left:0;top:0;width:2400px;height:1400px;background:url('assets/media/grain.png');background-size:256px 256px;opacity:.10;mix-blend-mode:overlay}
#flash,#dip{position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0}
#flash{background:__PAPER__}
#dip{background:__INK__}
.gl{position:absolute;left:0;top:0;width:1920px;height:40px;opacity:0;background:__GL__;mix-blend-mode:screen}
#gl1{background:__GL1__}#gl2{background:__GL2__}
""")
TOKENS = {"__INKS__": rgba(INK, .65), "__INK__": INK, "__PAPER__": PAPER, "__ACCENT__": ACCENT, "__STONE__": STONE, "__ALERT__": ALERT, "__ALERTINK__": ALERT_INK,
          "__PARCH__": PARCHMENT, "__ACCENT45__": rgba(ACCENT, .45), "__ALERT25__": rgba(ALERT, .28), "__INK62__": rgba(INK, .62), "__INK0__": rgba(INK, 0), "__ACC0__": rgba(ACCENT, 0), "__ACC55__": rgba(ACCENT, .55), "__PAP35__": rgba(PAPER, .35), "__PAP0__": rgba(PAPER, 0), "__INK55__": rgba(INK, .55),
          "__SCR35__": rgba(INK, SCRIM_ALPHA * .5), "__SCR__": rgba(INK, SCRIM_ALPHA), "__VIG__": rgba(INK, .45), "__CAP__": CAPTION, "__GL__": rgba(ACCENT, .8), "__GL1__": rgba(PAPER, .5), "__GL2__": rgba(ALERT, .7)}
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
function st(sel,t,p){tl.set(T(sel),P(p),t);}
function cnt(sel,a,b,t,d,fmt,ease){const els=T(sel);const o={v:a};els.forEach(el=>{el.textContent=fm[fmt](a);});
  tl.fromTo(o,{v:a},{v:b,duration:d,ease:ease||'power2.out',immediateRender:false,onUpdate(){els.forEach(el=>{el.textContent=fm[fmt](o.v);});}},t);}

"""
