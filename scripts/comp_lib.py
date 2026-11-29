#!/usr/bin/env python3
"""Shared helpers for build_comp.py: word anchors, cue times, scene class, CSS and JS prelude.

Everything on screen is timed from assets/audio/vo/words.json (voice is the clock) and
assets/audio/cues.json (sound cues), so picture and sound stay locked if the VO is regenerated.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS = json.loads((ROOT / "assets/audio/vo/words.json").read_text())
CUES = json.loads((ROOT / "assets/audio/cues.json").read_text())["cues"]
MANIFEST = {i["file"].split("/")[-1]: i for i in json.loads((ROOT / "assets/MANIFEST.json").read_text())["images"]}
TIMING = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())
FILM = round(TIMING["film_duration"], 2)
FPS = 30


def _norm(s):
    return re.sub(r"[^a-z0-9$%.]", "", s.lower()).strip(".")


_NW = [_norm(w["text"]) for w in WORDS]


def W(phrase, n=1, end=False, near=None):
    """Start (or end) time in seconds of the n-th occurrence of a phrase in the narration.
    With near=t the occurrence closest to t is used instead."""
    toks = [_norm(t) for t in phrase.split()]
    hits = [i for i in range(len(_NW) - len(toks) + 1) if _NW[i : i + len(toks)] == toks]
    if not hits:
        raise SystemExit("anchor not found: %r" % phrase)
    if near is not None:
        i = min(hits, key=lambda k: abs(WORDS[k]["start"] - near))
    else:
        i = hits[n - 1]
    return WORDS[i + len(toks) - 1]["end"] if end else WORDS[i]["start"]


def C(name, n=1):
    hits = [c["t"] for c in CUES if c["cue"] == name]
    if not hits:
        raise SystemExit("cue not found: " + name)
    return hits[n - 1]


def tpl(s, **kw):
    for k, v in kw.items():
        s = s.replace("@%s@" % k, str(v))
    return s


def f3(x):
    return ("%.3f" % x).rstrip("0").rstrip(".")


def credit(img):
    m = MANIFEST[img]
    a = re.sub(r"<[^>]+>", "", m.get("author", "") or "")
    a = re.sub(r"\s+", " ", a).strip()
    if len(a) > 46:
        a = a[:44].rsplit(" ", 1)[0] + "..."
    lic = m["license"].replace("Public domain", "Public domain").strip()
    src = m.get("source", "Wikimedia Commons")
    parts = [p for p in [a, lic, src] if p and p.lower() != "unknown"]
    return "Photo: " + ", ".join(parts)


CSS = """
#root{position:absolute;inset:0;background:#D5D9DB;overflow:hidden;font-family:'Roboto',sans-serif;color:#0F1214}
#root *{box-sizing:border-box}
.shot{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden}
.abs{position:absolute}
.lg{font-family:'League Gothic',sans-serif;font-weight:400;letter-spacing:-0.01em;line-height:.86;white-space:nowrap}
.or{color:#DA3A0A}
.ink2{color:#5C6368}
.plate{position:absolute;background:#F2F3F3;box-shadow:10px 14px 28px rgba(0,0,0,.28)}
.mono{font-family:'IBM Plex Mono',monospace;font-size:34px;line-height:49px;white-space:pre;color:#0F1214}
.src{position:absolute;left:96px;top:988px;font-size:24px;line-height:30px;color:#5C6368;white-space:nowrap}
.src.on-dark{color:#F2F3F3;background:#0F1214;padding:2px 12px;left:96px}
.chap{position:absolute;left:192px;top:905px;font-size:36px;font-weight:500;letter-spacing:.01em;color:#0F1214;white-space:nowrap}
.cap{position:absolute;font-size:36px;line-height:46px;color:#0F1214}
.q{font-weight:500;font-size:76px;line-height:92px;color:#0F1214}
.sq{position:absolute;background:#0F1214}
.ph{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover}
.hide{opacity:0}
"""

JS_PRE = """
const tl=gsap.timeline({paused:true});
const on=(s,t)=>tl.fromTo(s,{opacity:0},{opacity:1,duration:.001,ease:"none"},t);
const off=(s,t)=>tl.fromTo(s,{opacity:1},{opacity:0,duration:.001,ease:"none"},t);
const pop=(s,t,d)=>tl.fromTo(s,{opacity:0,y:24},{opacity:1,y:0,duration:d||.45,ease:"power3.out"},t);
const wipe=(s,t,d)=>tl.fromTo(s,{opacity:1,clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:d||.45,ease:"power3.out"},t);
const grow=(s,t,d,o)=>tl.fromTo(s,{opacity:1,scaleX:0,transformOrigin:o||"0% 50%"},{scaleX:1,duration:d||.4,ease:"power3.out"},t);
const rise=(s,t,d)=>tl.fromTo(s,{opacity:1,scaleY:0,transformOrigin:"50% 100%"},{scaleY:1,duration:d||.9,ease:"power3.out"},t);
const stamp=(s,t)=>tl.fromTo(s,{opacity:0,scale:1.12},{opacity:1,scale:1,duration:.18,ease:"expo.out"},t);
const push=(s,t,d,a,b,ox,oy)=>tl.fromTo(s,{scale:a,transformOrigin:(ox||"50%")+" "+(oy||"50%")},{scale:b,duration:d,ease:"power2.out"},t);
const count=(sel,a,b,t,d,fmt,ease)=>{const o={v:a};const el=document.querySelector(sel);tl.fromTo(o,{v:a},{v:b,duration:d,ease:ease||"power2.inOut",onUpdate(){el.textContent=fmt(o.v)}},t);};
const fmtI=v=>String(Math.round(v));
const fmtC=v=>Math.round(v).toLocaleString("en-US");
"""


class Scene:
    def __init__(self, sid, t0, t1, title=""):
        self.sid, self.t0, self.t1, self.title = sid, t0, t1, title
        self.parts, self.js, self.n = [], [], 0

    def L(self, t):
        return f3(round(t - self.t0, 3))

    def shot(self, a, b, html, js="", cls="", name=None):
        self.n += 1
        sid = name or "%s-%02d" % (self.sid, self.n)
        a = max(a, self.t0)
        b = min(b, self.t1)
        assert b - a > 0.05, (sid, a, b)
        html = html.replace("@id@", sid)
        js = js.replace("@id@", sid)
        # @T:12.5@ -> local seconds for absolute time 12.5
        js = re.sub(r"@T:([-0-9.]+)@", lambda m: self.L(float(m.group(1))), js)
        self.parts.append(
            '<div id="%s" class="clip shot %s" data-start="%s" data-duration="%s" data-track-index="0"><div id="%s-d" class="abs" style="left:0;top:0;width:1920px;height:1080px">%s</div></div>'
            % (sid, cls, self.L(a), f3(round(b - a, 3)), sid, html)
        )
        drift = "tl.fromTo('#%s-d',{scale:1,transformOrigin:'50%% 50%%'},{scale:1.012,duration:%s,ease:'none'},%s);" % (sid, f3(round(b - a, 3)), self.L(a))
        self.js.append("/* %s */\n%s%s" % (sid, js, drift))
        return sid

    def render(self):
        return (
            "<template>\n<style>"
            + CSS
            + "</style>\n"
            + '<div id="root" data-composition-id="%s" data-width="1920" data-height="1080" data-start="0" data-duration="%s">\n'
            % (self.sid, f3(self.t1 - self.t0))
            + "\n".join(self.parts).replace("/*", "/<i></i>*")
            + "\n</div>\n<script>\n"
            + JS_PRE
            + "\n".join(self.js)
            + '\nwindow.__timelines["%s"]=tl;\n</script>\n</template>\n' % self.sid
        )
