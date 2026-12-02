#!/usr/bin/env python3
"""Sound design for "The Hungry Machine", synthesized from filtered noise, modal partials and sine sweeps.
No stock whooshes or samples. Every motion event of every shot in script/shots.json gets a sound:

  cut tick on every shot start, a transition whoosh per recipe, number hits and counter ticks on big_num/counter_hud,
  per-word slams on type, staggered panel whooshes on photo_split, bar thunks, line-draw sweeps, grid ratchets,
  chapter impacts with reverse swells, a title riser, and a continuous room bed so there is never a dead stretch.

Outputs: assets/audio/stems/sfx.wav (stereo spot cues), room.wav (bed), assets/audio/cues.json (compat with mix.py,
no ducks), assets/audio/sfx_events.json (every event: time, kind, shot) and assets/audio/sfx/CUES.md (summary).
"""
import json
from collections import Counter
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from common import ROOT, MIX_SR as SR

AUD = ROOT / "assets" / "audio"
STEM = AUD / "stems"
RNG = np.random.default_rng(20261129)


def bp(x, a, b, order=2):
    return sosfilt(butter(order, [a, min(b, SR / 2 - 100)], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def tt(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return RNG.standard_normal(int(d * SR))


def norm(x, p=0.9):
    return x / (np.max(np.abs(x)) + 1e-9) * p


def whoosh(d=0.45, up=True, lo=250, hi=7000, bands=7):
    """Noise swept across geometric bands: Gaussian band envelopes march up or down the spectrum."""
    t = tt(d)
    n = noise(d)
    fc = np.geomspace(lo, hi, bands)
    y = np.zeros_like(t)
    for i, f in enumerate(fc):
        pos = (i / (bands - 1)) if up else (1 - i / (bands - 1))
        env = np.exp(-0.5 * ((t / d - (0.15 + 0.7 * pos)) / 0.16) ** 2)
        y += bp(n, f * 0.8, f * 1.25) * env
    y *= np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)
    return norm(y)


def hit(depth=1.0, d=0.7, bright=0.4):
    t = tt(d)
    f = 46 + 130 * np.exp(-t * 30)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (6.5 / depth))
    nz = lp(noise(d), 2600 + 3000 * bright) * np.exp(-t * 28) * 0.7
    y = np.tanh((body + nz) * 1.5)
    return norm(y)


def tick(f=2200, d=0.03):
    t = tt(d)
    y = (np.sin(2 * np.pi * f * t) + 0.5 * bp(noise(d), f * 0.6, f * 2.5)) * np.exp(-t * (5.5 / d))
    return norm(y)


def blip(f=880, d=0.09):
    t = tt(d)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * (4.5 / d)) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * (7 / d))
    return norm(y)


def thunk(f=140, d=0.22):
    t = tt(d)
    y = np.sin(2 * np.pi * (f + 90 * np.exp(-t * 40)) * t) * np.exp(-t * 20) + 0.4 * lp(noise(d), 1800) * np.exp(-t * 60)
    return norm(np.tanh(y * 1.4))


def riser(d=0.6, f0=300, f1=4500):
    t = tt(d)
    n = noise(d)
    sw = hp(n, 400) * (t / d) ** 2
    f = np.geomspace(f0, f1, len(t))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d) ** 2 * 0.4
    y = (sw * 0.8 + tone) * np.minimum(1, (d - t) / 0.01)
    return norm(y)


def rev_swell(d=1.3):
    t = tt(d)
    y = bp(noise(d), 200, 6000) * (t / d) ** 3 + lp(noise(d), 300) * (t / d) ** 2 * 2
    return norm(y)


def metal(f0=420, d=2.2):
    t = tt(d)
    ratios = [1, 2.76, 5.4, 8.9, 13.1]
    y = sum(np.sin(2 * np.pi * f0 * r * t + RNG.uniform(0, 6)) * np.exp(-t * (1.6 + 1.2 * i)) / (1 + i) for i, r in enumerate(ratios))
    return norm(y)


def stutter(d=0.22):
    y = np.zeros(int(d * SR))
    k = 0
    t = 0.0
    while t < d - 0.02:
        c = tick(RNG.uniform(900, 5200), 0.012) * RNG.uniform(0.4, 1.0)
        i = int(t * SR)
        y[i:i + len(c)] += c[: len(y) - i]
        t += RNG.uniform(0.012, 0.035)
        k += 1
    return norm(y)


def shimmer(d=1.6):
    t = tt(d)
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (2 + i)) for i, f in enumerate((1760, 2349, 3520, 4699)))
    return norm(y)


def room_bed(d):
    t = tt(d)
    drone = sum(np.sin(2 * np.pi * f * t + RNG.uniform(0, 6)) * a for f, a in ((55, 1), (82.4, 0.5), (110.3, 0.35), (164.8, 0.2)))
    drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
    air = lp(noise(d), 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t + 1))
    return norm(drone * 0.6 + air * 0.4)


class Track:
    def __init__(self, total):
        self.n = int((total + 3) * SR)
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)
        self.ev = []

    def put(self, x, t, db, pan=0.0, kind="", shot=""):
        i = int(max(t, 0) * SR)
        if i >= self.n:
            return
        g = 10 ** (db / 20)
        a = np.sqrt(0.5 * (1 - pan))
        b = np.sqrt(0.5 * (1 + pan))
        m = min(len(x), self.n - i)
        self.L[i:i + m] += x[:m] * g * a
        self.R[i:i + m] += x[:m] * g * b
        self.ev.append(dict(t=round(t, 3), kind=kind, shot=shot, db=db))


def counter_ticks(T, t0, dur, f0, f1, n, db, sid, kind="counter_tick"):
    """n ticks, eased so they run fast in the middle and settle at the end, pitch rising f0 to f1."""
    for k in range(n):
        u = k / max(n - 1, 1)
        te = t0 + dur * (1 - (1 - u) ** 1.7)
        T.put(tick(f0 * (f1 / f0) ** u, 0.025), te, db + 4 * u, RNG.uniform(-0.3, 0.3), kind, sid)


def design(shots, total):
    T = Track(total)
    pan_dir = 1
    for s in shots:
        sid, t0, d, r, a = s["id"], s["t0"], s["dur"], s["recipe"], s["args"]
        pan_dir *= -1
        T.put(tick(3200, 0.012), t0, -24, 0, "cut_tick", sid)
        words = len(a.get("text", "").split())
        if r in ("photo_push", "zoom_crop", "photo_pan", "photo_mask"):
            T.put(whoosh(0.45, up=(pan_dir > 0)), t0 - 0.06, -17, 0.5 * pan_dir, "whoosh_" + r, sid)
            T.put(thunk(110, 0.2), t0 + 0.34, -22, 0, "land_thunk", sid)
            if a.get("kicker"):
                T.put(blip(1320, 0.06), t0 + 0.30, -26, -0.3 * pan_dir, "kicker_blip", sid)
            if a.get("text"):
                T.put(tick(2600, 0.02), t0 + 0.55, -24, 0.3, "text_tick", sid)
        elif r == "photo_split":
            n = max(len(a.get("img", "x").split(",")), 2)
            for k in range(n):
                T.put(whoosh(0.32, up=(k % 2 == 0), lo=300 + 120 * k), t0 + 0.12 * k - 0.04, -18, -0.7 + 1.4 * k / (n - 1), "panel_whoosh", sid)
                T.put(thunk(120 + 25 * k, 0.16), t0 + 0.12 * k + 0.26, -22, -0.7 + 1.4 * k / (n - 1), "panel_land", sid)
            T.put(blip(1760, 0.07), t0 + 0.12 * n + 0.2, -25, 0, "text_blip", sid)
        elif r in ("big_num", "counter_hud"):
            T.put(riser(0.5), t0 - 0.38, -22, 0, "pre_riser", sid)
            nt = 20 if r == "big_num" else 26
            counter_ticks(T, t0 + 0.08, 1.15, 1500, 3800, nt, -23, sid)
            T.put(hit(1.0, 0.7), t0 + 1.25 if d > 2.0 else t0 + 0.9, -9, 0, "number_hit", sid)
            T.put(shimmer(1.2), t0 + 1.25 if d > 2.0 else t0 + 0.9, -27, 0, "number_shimmer", sid)
            T.put(blip(1320, 0.07), t0 + 1.5, -25, 0.3 * pan_dir, "label_blip", sid)
        elif r == "type":
            tw = max(words, 1)
            step = min(0.22, max(0.12, (d - 0.5) / tw))
            for k in range(tw):
                te = t0 + 0.12 + step * k
                T.put(thunk(150 + 12 * (k % 3), 0.12), te, -18, RNG.uniform(-0.4, 0.4), "word_slam", sid)
                T.put(tick(2800, 0.015), te, -22, 0.4 * pan_dir, "word_tick", sid)
            if a.get("kicker"):
                T.put(blip(990, 0.07), t0 + 0.06, -25, -0.4, "kicker_blip", sid)
        elif r == "chapter":
            T.put(rev_swell(1.3), t0 - 1.25, -17, 0, "reverse_swell", sid)
            T.put(hit(2.0, 1.2), t0 + 0.02, -6, 0, "chapter_impact", sid)
            T.put(metal(300 + 30 * int(a.get("num", "1")), 2.4), t0 + 0.02, -21, 0, "chapter_metal", sid)
            T.put(whoosh(0.5, up=False, lo=200, hi=5000), t0 + 0.05, -16, 0, "chapter_whoosh", sid)
            for k in range(3):
                T.put(blip(660 * 2 ** (k / 3), 0.08), t0 + 0.5 + 0.1 * k, -24, 0.4 * (k - 1), "chapter_arp", sid)
        elif r == "title":
            T.put(riser(1.6, 200, 6000), t0 - 0.2, -14, 0, "title_riser", sid)
            T.put(hit(2.4, 1.6), t0 + 1.3, -4, 0, "title_hit", sid)
            T.put(metal(220, 2.8), t0 + 1.3, -18, 0, "title_metal", sid)
            T.put(shimmer(2.0), t0 + 1.35, -22, 0, "title_shimmer", sid)
        elif r == "wall":
            for k in range(4):
                T.put(stutter(0.2), t0 + 0.1 + 0.55 * k, -22, RNG.uniform(-0.6, 0.6), "glitch_burst", sid)
            T.put(riser(0.7), t0 + 0.25, -24, 0, "wall_riser", sid)
            T.put(hit(1.2, 0.8), t0 + 0.95, -11, 0, "wall_hit", sid)
        elif r == "bars":
            for k in range(4):
                T.put(whoosh(0.2, up=True, lo=200, hi=2500, bands=4), t0 + 0.1 + 0.22 * k, -22, -0.5 + 0.33 * k, "bar_swish", sid)
                T.put(thunk(110 + 22 * k, 0.2), t0 + 0.26 + 0.22 * k, -17, -0.5 + 0.33 * k, "bar_thunk", sid)
            T.put(blip(1480, 0.1), t0 + 1.25, -22, 0, "bar_label", sid)
        elif r == "line":
            t = tt(1.4)
            sweep = np.sin(2 * np.pi * np.cumsum(np.geomspace(300, 1500, len(t))) / SR) * 0.5 + bp(noise(1.4), 1000, 5000) * 0.35
            T.put(norm(sweep * np.minimum(1, t / 0.05) * np.minimum(1, (1.4 - t) / 0.2)), t0 + 0.12, -23, 0, "line_draw_sweep", sid)
            for k in range(5):
                T.put(tick(1800 + 220 * k, 0.02), t0 + 0.35 + 0.22 * k, -26, 0.3, "gridline_tick", sid)
            T.put(blip(1760, 0.12), t0 + 1.55, -20, 0.2, "line_end_dot", sid)
        elif r == "grid":
            for k in range(46):
                u = k / 45
                T.put(tick(1100 + 1500 * u, 0.015), t0 + 0.1 + 1.5 * u ** 1.5, -27 + 4 * u, RNG.uniform(-0.5, 0.5), "grid_ratchet", sid)
            T.put(hit(1.0, 0.6), t0 + 1.7, -11, 0, "grid_land", sid)
        elif r == "rank":
            for k in range(10):
                T.put(tick(2800 - 160 * k, 0.025), t0 + 0.12 + 0.075 * k, -21, -0.6 + 0.13 * k, "rank_tick", sid)
                T.put(thunk(210 - 12 * k, 0.1), t0 + 0.14 + 0.075 * k, -25, -0.6 + 0.13 * k, "rank_bar", sid)
            T.put(hit(1.0, 0.6), t0 + 1.1, -12, 0, "rank_total", sid)
        elif r == "compare":
            T.put(whoosh(0.4, up=True), t0 - 0.03, -19, -0.6, "compare_left", sid)
            T.put(whoosh(0.4, up=False), t0 + 0.28, -19, 0.6, "compare_right", sid)
            counter_ticks(T, t0 + 0.2, 1.0, 1400, 3000, 14, -24, sid)
            T.put(hit(1.0, 0.6), t0 + 1.3, -11, 0, "compare_hit", sid)
        elif r == "diagram":
            nodes = max(len(a.get("nodes", "A,B,C,D").split(",")), 3)
            for k in range(nodes):
                T.put(blip(660 * 2 ** (k / 4), 0.1), t0 + 0.2 + 0.4 * k, -20, -0.6 + 1.2 * k / (nodes - 1), "node_pop", sid)
                T.put(whoosh(0.18, up=True, lo=500, hi=4000, bands=4), t0 + 0.4 * k + 0.08, -25, -0.6 + 1.2 * k / (nodes - 1), "link_swish", sid)
            T.put(hit(1.0, 0.6), t0 + 0.2 + 0.4 * nodes, -14, 0, "diagram_land", sid)
        elif r == "ticker":
            k, te = 0, t0 + 0.1
            while te < t0 + d - 0.3:
                T.put(tick(1600 + 150 * (k % 4), 0.02), te, -24, (k % 4 - 1.5) * 0.3, "ticker_tick", sid)
                te += 0.11
                k += 1
            T.put(hit(1.0, 0.6), t0 + 0.1, -13, 0, "ticker_start", sid)
        elif r == "timeline":
            for k in range(3):
                T.put(blip(520 * 2 ** (k / 3), 0.12), t0 + 0.2 + 0.5 * k, -20, -0.5 + 0.5 * k, "timeline_blip", sid)
                T.put(thunk(130, 0.15), t0 + 0.2 + 0.5 * k, -20, -0.5 + 0.5 * k, "timeline_thunk", sid)
        elif r == "end":
            T.put(rev_swell(1.0), t0 - 0.9, -18, 0, "end_swell", sid)
            T.put(hit(2.0, 1.4), t0 + 0.05, -8, 0, "end_hit", sid)
            T.put(metal(260, 2.5), t0 + 0.05, -20, 0, "end_metal", sid)
        elif r == "credits":
            for k in range(8):
                T.put(tick(1500 + 100 * k, 0.02), t0 + 0.3 + 0.4 * k, -27, RNG.uniform(-0.4, 0.4), "credit_tick", sid)
            T.put(shimmer(2.0), t0 + 0.1, -26, 0, "credits_shimmer", sid)
        # tail sweep into the next cut on shots that last 3.2 s or more
        if d >= 3.2:
            T.put(whoosh(0.28, up=(pan_dir < 0), lo=400, hi=6000), t0 + d - 0.3, -26, -0.4 * pan_dir, "exit_swish", sid)
        # mid-shot drift: a soft tick pair keeps long shots alive
        if d >= 4.2:
            T.put(blip(1100, 0.05), t0 + d / 2, -29, 0.4 * pan_dir, "mid_blip", sid)
    return T


def main():
    sj = json.loads((ROOT / "script" / "shots.json").read_text())
    total = sj["film"]
    T = design(sj["shots"], total)
    STEM.mkdir(parents=True, exist_ok=True)
    sfx = np.stack([T.L, T.R], axis=1)
    pk = np.max(np.abs(sfx))
    if pk > 0.98:
        sfx *= 0.98 / pk
    sf.write(STEM / "sfx.wav", sfx.astype(np.float32), SR, subtype="PCM_24")
    rb = room_bed(total + 3)
    rb = rb * np.minimum(1, tt(total + 3) / 1.5)
    sf.write(STEM / "room.wav", (rb * 10 ** (-30 / 20)).astype(np.float32), SR, subtype="PCM_24")
    (AUD / "cues.json").write_text(json.dumps(dict(cues=[], duck=[]), indent=1))
    (AUD / "sfx_events.json").write_text(json.dumps(sorted(T.ev, key=lambda e: e["t"]), indent=0))
    (AUD / "sfx").mkdir(exist_ok=True)
    c = Counter(e["kind"] for e in T.ev)
    lines = ["# Sound cues", "", "Generated by `scripts/make_sfx.py` from `script/shots.json`. Every shot start and every motion event has a cue; times are in `assets/audio/sfx_events.json`.",
             "All sounds are synthesized (filtered noise, modal partials, sine sweeps). No stock whooshes.", "", f"{len(T.ev)} events over {len(sj['shots'])} shots.", "", "| Cue kind | Count |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in c.most_common()]
    (AUD / "sfx" / "CUES.md").write_text("\n".join(lines) + "\n")
    print(len(T.ev), "events,", len(sj["shots"]), "shots")


if __name__ == "__main__":
    main()
