#!/usr/bin/env python3
"""Motion kit for build_comp.py: timing from words.json, Shot/Scene classes, themes, always-on word captions,
CSS and the GSAP prelude. Fast-reel look: bold sans type, flat colour themes, hard cuts with flash and wipe accents.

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
FILM = round(TIMING["film_duration"], 2)
# theme: background, foreground, accent (highlight bar / key line)
THEMES = {
    "ink": ("#0B0B10", "#F5F2EA", "#FFD21F"),
    "paper": ("#F1EEE4", "#101014", "#2447F5"),
    "yellow": ("#FFD21F", "#101014", "#2447F5"),
    "blue": ("#2447F5", "#FFFFFF", "#FFD21F"),
}
YEL = "#FFD21F"


def f3(x):
    return ("%.3f" % x).rstrip("0").rstrip(".")


def esc(s):
    return _html.escape(s, quote=False)


def fit(lines, maxw, maxh, cap=330, k=0.72, lh=0.98):
    """Largest font px so that `lines` (uppercase bold sans) fit maxw x maxh."""
    n = max(len(x) for x in lines)
    return int(min(cap, maxw / (k * max(n, 1)), maxh / (len(lines) * lh)))


class Shot:
    def __init__(self, scene, spec, a, b, idx):
        self.S, self.spec, self.sid, self.args = scene, spec, spec["id"], spec["args"]
        self.a, self.b, self.dur, self.i = a, b, round(b - a, 3), idx
        self.parts, self.js = [], []
        self.rng = random.Random(self.sid)
        self.abs0 = spec["t0"]
        self.n = int(self.args.get("n", spec["id"][1:]))
        self.theme = self.args.get("theme", "ink")
        self.bgc, self.fg, self.acc = THEMES[self.theme]
        self.sp = [w for w in WORDS if self.abs0 - 0.05 <= w["start"] < spec["t1"] - 0.05]

    # --- timing -------------------------------------------------------------------------------
    def t(self, x):
        return f3(self.a + x)

    def vt(self, n, lo=0.2, hi=None):
        """n shot-relative times synced to spoken words of the shot (evenly spaced fallback)."""
        hi = self.dur - 0.2 if hi is None else hi
        sp = self.sp
        out = []
        for i in range(n):
            if sp:
                x = sp[min(len(sp) - 1, int(i * len(sp) / n))]["start"] - self.abs0
            else:
                x = lo + i * (hi - lo) / max(1, n)
            x = max(x, lo)
            if out and x < out[-1] + 0.06:
                x = out[-1] + 0.06
            out.append(round(min(x, max(self.dur - 0.1, lo)), 3))
        return out

    # --- emit ---------------------------------------------------------------------------------
    def h(self, s):
        self.parts.append(s)

    def j(self, s):
        self.js.append(s)

    def q(self, s):
        return "#%s %s" % (self.sid, s)

    def ft(self, sel, x, d, a, b, ease="power3.out", extra=""):
        self.js.append("ft('%s',%s,%s,'%s','%s','%s','%s');" % (self.q(sel), self.t(x), f3(max(d, 0.02)), a, b, ease, extra))

    def rep(self, sel, x, d, a, b, period, ease="none"):
        self.js.append("rep('%s',%s,%s,'%s','%s',%s,'%s');" % (self.q(sel), self.t(x), f3(d), a, b, f3(period), ease))

    def cnt(self, sel, a, b, x, d, fmt="c", ease="power2.out"):
        self.js.append("cnt('%s',%s,%s,%s,%s,'%s','%s');" % (self.q(sel), a, b, self.t(x), f3(d), fmt, ease))

    # --- shell: decor + content + cut accents --------------------------------------------------
    def seal_layers(self):
        """Wrap collected content in the shot shell: animated decor behind, slow push on content, flash and wipe on top."""
        content = "".join(self.parts)
        n = self.n
        kind = ("grid", "rings", "stripes", "blobs")[n % 4]
        dec = {
            "grid": '<div data-layout-allow-occlusion class="dec dgrid"></div>',
            "rings": '<div data-layout-allow-occlusion class="dec"><i class="rg r1"></i><i class="rg r2"></i></div>',
            "stripes": '<div data-layout-allow-occlusion class="dec dstr"></div>',
            "blobs": '<div data-layout-allow-occlusion class="dec"><i class="bl b1"></i><i class="bl b2"></i></div>',
        }[kind]
        fl = '<div data-layout-allow-occlusion class="flash"></div>' if n % 3 == 0 else ""
        wp = '<div data-layout-allow-occlusion class="wipe"></div>' if n % 2 == 1 else ""
        self.parts = [dec, '<div class="pw">%s</div>' % content, fl, wp]
        d = self.dur
        if kind == "grid":
            self.ft(".dgrid", 0, d, "x:0;y:0", "x:-96;y:-48", "none")
        elif kind == "rings":
            self.ft(".r1", 0, d, "rotate:0;scale:1", "rotate:40;scale:1.08", "none")
            self.ft(".r2", 0, d, "rotate:0;scale:1", "rotate:-60;scale:.92", "none")
        elif kind == "stripes":
            self.ft(".dstr", 0, d, "x:0", "x:-160", "none")
        else:
            self.ft(".b1", 0, d, "x:0;y:0;scale:1", "x:120;y:-60;scale:1.2", "sine.inOut")
            self.ft(".b2", 0, d, "x:0;y:0;scale:1", "x:-100;y:80;scale:.85", "sine.inOut")
        self.ft(".pw", 0, d, "scale:1;rotate:0", "scale:1.05;rotate:%s" % (0.4 if n % 2 else -0.4), "sine.inOut")
        if fl:
            self.ft(".flash", 0, 0.14, "opacity:.9", "opacity:0", "power2.out")
        if wp:
            self.ft(".wipe", 0, 0.24, "x:-2300", "x:2300", "power2.inOut")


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
        sh.seal_layers()
        self.parts.append('<div id="%s" class="clip shot t-%s" data-start="%s" data-duration="%s" data-track-index="0">%s</div>' % (sh.sid, sh.theme, f3(sh.a), f3(sh.dur), "".join(sh.parts)))
        self.js.append("/* %s */\n%s" % (sh.sid, "\n".join(sh.js)))

    def captions(self):
        """Always-on word captions: 1 to 3 lowercase words at a time in a dark pill, key words on a yellow bar."""
        ws = [w for w in WORDS if self.t0 - 0.001 <= w["start"] < self.t1 - 0.001]
        chunks, cur = [], []
        for i, w in enumerate(ws):
            cur.append(w)
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            chars = sum(len(x["text"]) for x in cur)
            brk = (re.search(r"[.?!,:;]$", w["text"]) or len(cur) >= 3 or chars >= 17
                   or (nxt and nxt["start"] - w["end"] > 0.35) or nxt is None)
            if brk:
                chunks.append(cur)
                cur = []
        html, js = [], []
        for k, c in enumerate(chunks):
            txt = " ".join('<b class="em">%s</b>' % esc(w["text"].lower()) if w.get("emph") else esc(w["text"].lower()) for w in c)
            n = sum(len(w["text"]) for w in c) + len(c) - 1
            size = 96 if n <= 14 else (84 if n <= 22 else 72)
            html.append('<div class="cp" id="cp%d" style="font-size:%dpx">%s</div>' % (k, size, txt))
            s0 = max(self.L(c[0]["start"]) - 0.03, 0)
            nxt0 = self.L(chunks[k + 1][0]["start"]) - 0.03 if k + 1 < len(chunks) else None
            e0 = self.L(c[-1]["end"]) + 0.18
            if nxt0 is not None:
                e0 = min(e0, nxt0)
            e0 = max(e0, s0 + 0.2)
            js.append("ft('#cp%d',%s,.09,'opacity:0;scale:.86','opacity:1;scale:1','back.out(2.2)');" % (k, f3(s0)))
            js.append("ft('#cp%d',%s,.04,'opacity:1','opacity:0','none');" % (k, f3(max(e0 - 0.04, s0 + 0.1))))
        self.parts.append('<div id="caps" class="clip" data-start="0" data-duration="%s" data-track-index="1" style="position:absolute;left:0;top:0;width:1920px;height:1080px">%s</div>' % (f3(self.t1 - self.t0), "".join(html)))
        self.js.append("/* captions */\n" + "\n".join(js))
        return len(chunks)

    def render(self):
        return (
            "<template>\n<style>" + CSS + ("#root{background:transparent}" if self.sid.startswith("caps") else "") + "</style>\n"
            + '<div id="root" data-composition-id="%s" data-width="1920" data-height="1080" data-start="0" data-duration="%s">\n' % (self.sid, f3(self.t1 - self.t0))
            + "\n".join(self.parts)
            + "\n</div>\n<script>\n" + JS_PRE + "\n".join(self.js)
            + '\nwindow.__timelines["%s"]=tl;\n</script>\n</template>\n' % self.sid
        )


CSS = """
#root{position:absolute;inset:0;background:#0B0B10;overflow:hidden;font-family:'Inter',sans-serif;color:#F5F2EA}
#root *{box-sizing:border-box}
.shot{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden}
.t-ink{background:#0B0B10;color:#F5F2EA}.t-paper{background:#F1EEE4;color:#101014}.t-yellow{background:#FFD21F;color:#101014}.t-blue{background:#2447F5;color:#fff}
.abs{position:absolute}
.pw{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:960px 400px}
.dec{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden;pointer-events:none}
.dgrid{left:-100px;top:-100px;width:2120px;height:1280px;background-image:radial-gradient(circle,currentColor 3px,transparent 3.5px);background-size:96px 96px;opacity:.12}
.dstr{left:-200px;top:-100px;width:2320px;height:1280px;background-image:repeating-linear-gradient(115deg,currentColor 0,currentColor 3px,transparent 3px,transparent 80px);opacity:.09}
.rg{position:absolute;border-radius:50%;border:26px solid currentColor;opacity:.1}
.r1{left:1050px;top:-380px;width:1100px;height:1100px}.r2{left:-420px;top:380px;width:900px;height:900px;border-width:18px}
.bl{position:absolute;border-radius:50%;background:currentColor;opacity:.08}
.b1{left:1200px;top:-200px;width:900px;height:900px}.b2{left:-300px;top:500px;width:800px;height:800px}
.flash{position:absolute;left:0;top:0;width:1920px;height:1080px;background:#fff;pointer-events:none}
.wipe{position:absolute;left:0;top:-100px;width:1700px;height:1280px;background:#FFD21F;transform:skewX(-14deg);pointer-events:none}
.t-yellow .wipe{background:#101014}
.big{font-weight:900;text-transform:uppercase;letter-spacing:-.02em;line-height:.98;text-align:center;white-space:nowrap}
.ctr{position:absolute;left:110px;top:60px;width:1700px;height:720px;display:flex;flex-direction:column;align-items:center;justify-content:center}
.ln{padding:0 .06em .04em;margin:0}
.ln>span{display:inline-block}
.pill{display:inline-block;font-weight:800;text-transform:uppercase;letter-spacing:.12em;font-size:40px;padding:12px 28px;border-radius:999px;background:currentColor}
.pill>span{color:var(--pc)}
.bar{position:absolute;height:22px;transform-origin:0 50%}
.card{position:absolute;background:#fff;color:#101014;border-radius:28px;box-shadow:0 30px 80px rgba(0,0,0,.35)}
.hl{position:relative;white-space:nowrap}.hl>b{position:relative;font-weight:inherit}
.hl>i{position:absolute;left:-.12em;right:-.12em;top:.1em;bottom:.02em;background:#FFD21F;transform-origin:0 50%;border-radius:.1em}
.cp{position:absolute;left:210px;top:850px;width:1500px;text-align:center;font-family:'Inter',sans-serif;font-weight:900;line-height:1.2;color:#fff;opacity:0;text-transform:lowercase;letter-spacing:-.01em;-webkit-text-stroke:14px #0B0B10;paint-order:stroke fill;white-space:nowrap}
.cp .em{display:inline-block;background:#FFD21F;color:#101014;border-radius:.2em;padding:0 .2em .06em;margin:0 .05em;-webkit-text-stroke:0}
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
