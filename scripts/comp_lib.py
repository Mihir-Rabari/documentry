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
MAN = {i["id"]: i for i in json.loads((ROOT / "assets/MANIFEST.json").read_text())["images"]} if (ROOT / "assets/MANIFEST.json").exists() else {}
FILM = round(TIMING["film_duration"], 2)
INK, PAPER, ACCENT, DIM = "#0E0E0F", "#E9E4D8", "#D8A24A", "#8A867C"   # charcoal, bone, one muted amber, grey
HOT = ACCENT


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

    # --- Fern-style layers: calm, near-monochrome, slow ---------------------------------------
    def bg(self, img=None, scrim=0.35, kb=None):
        """Charcoal base with vignette, slow grain drift and an optional desaturated image on a long, slow push."""
        h = ['<div class="bgf"></div>']
        if img:
            h.append('<div data-layout-allow-occlusion class="phw"><img data-layout-allow-occlusion class="ph" src="%s" alt=""></div>' % img_src(img))
            h.append('<div data-layout-allow-occlusion class="scrim" style="background:rgba(14,14,15,%.2f)"></div>' % scrim)
        h.append('<div data-layout-allow-occlusion class="vig"></div><div data-layout-allow-occlusion class="grain"></div>')
        self.h("".join(h))
        self.ft(".grain", 0, self.dur, "x:0;y:0", "x:-60;y:-40", "none")
        if img:
            s0, s1, x0, y0, x1, y1 = (kb or (1.0, 1.08, 0, 0, -30, -12))[:6]
            self.ft(".phw", 0, self.dur, "scale:%s;x:%s;y:%s" % (s0, x0, y0), "scale:%s;x:%s;y:%s" % (s1, x1, y1), "sine.inOut")

    def chrome(self, kicker=None, photo=None, src=None):
        """Tiny source or credit line, bottom left. No timecode, no counters."""
        line = credit(photo) if photo else (src or "")
        if line:
            self.h('<div class="srcl">%s</div>' % esc(line))
            self.ft(".srcl", 0.8, 1.2, "opacity:0", "opacity:.55", "sine.inOut")

    def trans(self):
        """Entry transition: a slow dip from black (0.8 s), identical for every shot."""
        self.h('<div data-layout-allow-occlusion class="tx" style="background:%s"></div>' % INK)
        self.ft(".tx", 0, 0.8, "opacity:1", "opacity:0", "sine.inOut")

    def title(self, text, x, y, w, size=64, at=0.6, color=PAPER, cls="serif", d=1.6):
        """Small elegant type that fades in slowly with a few px of upward drift."""
        tid = "ti%d" % len(self.parts)
        self.h('<div class="abs %s %s" style="left:%dpx;top:%dpx;width:%dpx;font-size:%dpx;color:%s">%s</div>' % (cls, tid, x, y, w, size, color, esc(text)))
        self.ft("." + tid, at, d, "opacity:0;y:14", "opacity:1;y:0", "sine.out")

    def rule(self, x, y, w, at=0.4, d=1.6, color=DIM):
        rid = "ru%d" % len(self.parts)
        self.h('<div class="abs %s" style="left:%dpx;top:%dpx;width:%dpx;height:2px;background:%s;transform-origin:0 50%%"></div>' % (rid, x, y, w, color))
        self.ft("." + rid, at, d, "scaleX:0", "scaleX:1", "power2.inOut")

    def drift(self, sel, dx, dy, s0=1.0, s1=1.05):
        self.ft(sel, 0, self.dur, "x:0;y:0;scale:%s" % s0, "x:%s;y:%s;scale:%s" % (dx, dy, s1), "sine.inOut")

    def finish(self):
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
        """Minimal subtitles: whole sentences, small, low contrast, bottom centre. Off by default in index.html;
        the same text ships as script/captions.srt."""
        ws = [w for w in WORDS if self.t0 - 0.001 <= w["start"] < self.t1 - 0.001]
        sents, cur = [], []
        for w in ws:
            cur.append(w)
            if re.search(r"[.?!]$", w["text"]) or len(cur) >= 14:
                sents.append(cur)
                cur = []
        if cur:
            sents.append(cur)
        html, js = [], []
        for k, p in enumerate(sents):
            html.append('<div class="cp" id="cp%d">%s</div>' % (k, esc(" ".join(w["text"] for w in p))))
            s0 = max(self.L(p[0]["start"]) - 0.05, 0)
            e0 = self.L(p[-1]["end"]) + 0.25
            js.append("ft('#cp%d',%s,.35,'opacity:0','opacity:1','sine.out');" % (k, f3(s0)))
            js.append("ft('#cp%d',%s,.35,'opacity:1','opacity:0','sine.in');" % (k, f3(e0)))
        self.parts.append('<div id="caps" class="clip" data-start="0" data-duration="%s" data-track-index="1" style="position:absolute;left:0;top:0;width:1920px;height:1080px">%s</div>' % (f3(self.t1 - self.t0), "".join(html)))
        self.js.append("/* captions */\n" + "\n".join(js))
        return len(sents)

    def render(self):
        return (
            "<template>\n<style>" + CSS + ("#root{background:transparent}" if self.sid.startswith("caps") else "") + "</style>\n"
            + '<div id="root" data-composition-id="%s" data-width="1920" data-height="1080" data-start="0" data-duration="%s">\n' % (self.sid, f3(self.t1 - self.t0))
            + "\n".join(self.parts)
            + "\n</div>\n<script>\n" + JS_PRE + "\n".join(self.js)
            + '\nwindow.__timelines["%s"]=tl;\n</script>\n</template>\n' % self.sid
        )


CSS = """
#root{position:absolute;inset:0;background:#0E0E0F;overflow:hidden;font-family:'Inter',sans-serif;color:#E9E4D8}
#root *{box-sizing:border-box}
.shot{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:#0E0E0F}
.abs{position:absolute}
.serif{font-family:'EB Garamond',serif;font-weight:400;letter-spacing:.01em;line-height:1.15}
.sans{font-family:'Inter',sans-serif;font-weight:400;letter-spacing:.14em;text-transform:uppercase;line-height:1.4}
.mono{font-family:'IBM Plex Mono',monospace;white-space:nowrap}
.bgf{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,#161617 0,#0E0E0F 70%)}
.phw{position:absolute;left:0;top:0;width:1920px;height:1080px}
.ph{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;filter:grayscale(1) contrast(1.05) brightness(.8)}
.scrim{position:absolute;inset:0}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,transparent 48%,rgba(0,0,0,.62) 100%);pointer-events:none}
.grain{position:absolute;left:-100px;top:-100px;width:2120px;height:1280px;opacity:.07;pointer-events:none;background-image:repeating-radial-gradient(circle at 17% 23%,#fff 0,#fff 1px,transparent 1px,transparent 5px),repeating-radial-gradient(circle at 71% 61%,#fff 0,#fff 1px,transparent 1px,transparent 7px)}
.srcl{position:absolute;left:96px;top:1030px;font-family:'Inter',sans-serif;font-size:16px;letter-spacing:.08em;color:#8A867C;white-space:nowrap}
.tx{position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none}
.cp{position:absolute;left:260px;top:960px;width:1400px;text-align:center;font-family:'Inter',sans-serif;font-size:30px;line-height:40px;color:#E9E4D8;opacity:0;text-shadow:0 2px 14px rgba(0,0,0,.9)}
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

function _gl(sel){const cv=T(sel)[0];const R=new THREE.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true});R.setSize(1920,1080,false);R.setClearColor(0x0e0e0f,1);return R;}
const _ll=(la,lo,r)=>{const a=la*Math.PI/180,b=lo*Math.PI/180;return new THREE.Vector3(r*Math.cos(a)*Math.sin(b),r*Math.sin(a),r*Math.cos(a)*Math.cos(b));};
// Seekable globe: all state is a function of the proxy value S, which a GSAP tween drives. No clocks, no random.
function globe(sel,t,d,arcs,phase){if(typeof THREE==='undefined')return;const R=_gl(sel),sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(30,1920/1080,.1,100),g=new THREE.Group();sc.add(g);
  const m=new THREE.LineBasicMaterial({color:0xe9e4d8,transparent:true,opacity:.2});
  for(let la=-75;la<=75;la+=15){const p=[];for(let lo=0;lo<=360;lo+=6)p.push(_ll(la,lo,1));g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(p),m));}
  for(let lo=0;lo<360;lo+=15){const p=[];for(let la=-90;la<=90;la+=6)p.push(_ll(la,lo,1));g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(p),m));}
  const ls=arcs.map(a=>{const p=_ll(a[0],a[1],1),q=_ll(a[2],a[3],1),mid=p.clone().add(q).multiplyScalar(.5).normalize().multiplyScalar(1.45);const geo=new THREE.BufferGeometry().setFromPoints(new THREE.QuadraticBezierCurve3(p,mid,q).getPoints(64));geo.setDrawRange(0,0);const l=new THREE.Line(geo,new THREE.LineBasicMaterial({color:0xd8a24a}));g.add(l);return l;});
  const S={rot:phase,dist:6.2,arc:0};
  const draw=()=>{g.rotation.y=S.rot;g.rotation.x=.3;cam.position.set(0,0,S.dist);ls.forEach((l,i)=>{const u=Math.min(1,Math.max(0,S.arc*1.5-i*.15));l.geometry.setDrawRange(0,Math.round(u*65));});R.render(sc,cam);};
  tl.fromTo(S,{rot:phase,dist:6.2,arc:0},{rot:phase+.9,dist:5.0,arc:1,duration:d,ease:'sine.inOut',immediateRender:false,onUpdate:draw},t);draw();}
// Seekable corridor: receding rectangular frames, camera dollies along -z.
function corridor(sel,t,d){if(typeof THREE==='undefined')return;const R=_gl(sel),sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(50,1920/1080,.1,200);
  sc.fog=new THREE.Fog(0x0e0e0f,4,40);const m=new THREE.LineBasicMaterial({color:0xe9e4d8,transparent:true,opacity:.35});
  for(let i=0;i<40;i++){const z=-i*2,p=[[-2,-1.2],[2,-1.2],[2,1.2],[-2,1.2],[-2,-1.2]].map(a=>new THREE.Vector3(a[0],a[1],z));sc.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(p),m));}
  const S={z:2};const draw=()=>{cam.position.set(Math.sin(S.z*.05)*.2,0,S.z);R.render(sc,cam);};
  tl.fromTo(S,{z:2},{z:-14,duration:d,ease:'sine.inOut',immediateRender:false,onUpdate:draw},t);draw();}
"""
