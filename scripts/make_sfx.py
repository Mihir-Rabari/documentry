#!/usr/bin/env python3
"""Custom sound design for the reel, synthesized from filtered noise and sine partials (no samples), synced to the cuts.

Every shot start gets a short whoosh (pitch and level vary by recipe), big stat and slam shots add a sub impact,
counting numbers get a tick roll, the 13 people pop in with a bubble each, the phone shot gets a shutter click,
calendar cards a paper flip, the post card typing clicks, the bars rising sweeps, the $1B stat a till bell, the
end plate a chime. Muted inside the designed silences (common.silence_windows).

Outputs: assets/audio/stems/sfx.wav, room.wav (silent here), assets/audio/cues.json (duck windows for mix.py),
assets/audio/sfx_events.json and assets/audio/sfx/CUES.md.
"""
import json
from collections import Counter
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from common import ROOT, MIX_SR as SR, silence_windows

AUD = ROOT / "assets" / "audio"
STEM = AUD / "stems"
RNG = np.random.default_rng(20261203)


def bp(x, a, b, order=2):
    return sosfilt(butter(order, [a, min(b, SR / 2 - 100)], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def tt(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return RNG.standard_normal(int(d * SR))


def norm(x, p=0.9):
    return x / (np.max(np.abs(x)) + 1e-9) * p


def whoosh(d=0.28, f0=400, f1=5000, rise=True):
    t = tt(d)
    n = noise(d)
    out = np.zeros_like(t)
    for k in range(6):  # sweeping band-pass slices
        u = (t / d) if rise else (1 - t / d)
        c = f0 * (f1 / f0) ** u
        ph = np.cumsum(c) / SR
        out += np.sin(2 * np.pi * ph * (1 + 0.07 * k)) * 0.05
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return norm((bp(n, 500, 7000) * 0.6 + out) * env, 0.7)


def impact(f=48):
    t = tt(0.9)
    y = np.sin(2 * np.pi * (f + 60 * np.exp(-t * 20)) * t) * np.exp(-t * 4.5) + 0.3 * lp(noise(0.9), 500) * np.exp(-t * 14)
    return norm(np.tanh(y * 1.3))


def tick(f=1900):
    t = tt(0.04)
    return norm((np.sin(2 * np.pi * f * t) + 0.4 * bp(noise(0.04), 1000, 5000)) * np.exp(-t * 110), 0.6)


def pop(f=500):
    t = tt(0.12)
    return norm(np.sin(2 * np.pi * (f + 700 * np.exp(-t * 40)) * t) * np.exp(-t * 32), 0.7)


def shutter():
    t = tt(0.22)
    a = bp(noise(0.05), 1500, 6000) * np.exp(-tt(0.05) * 90)
    b = bp(noise(0.08), 800, 4000) * np.exp(-tt(0.08) * 50)
    out = np.zeros_like(t)
    out[:len(a)] += a
    out[int(0.09 * SR):int(0.09 * SR) + len(b)] += b * 0.8
    return norm(out, 0.7)


def paper(d=0.35):
    t = tt(d)
    return norm(bp(noise(d), 1800, 8000) * np.exp(-t * 10) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 18 * t))), 0.5)


def bell(f=1568):
    t = tt(1.1)
    y = sum(np.sin(2 * np.pi * f * k * t) * a * np.exp(-t * d) for k, a, d in ((1, 1, 4.5), (2.76, .5, 7), (5.4, .25, 11)))
    return norm(y, 0.6)


def chime():
    t = tt(1.6)
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4) * np.minimum(1, (t - o) * 80).clip(0) for f, o in ((784, 0), (988, 0.12), (1319, 0.24)))
    return norm(y, 0.6)


def sweep(d=0.5, f0=300, f1=1800):
    t = tt(d)
    ph = np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR
    return norm(np.sin(2 * np.pi * ph) * np.minimum(1, t / 0.02) * np.exp(-((t - d) ** 2) * 0) * np.minimum(1, (d - t) / 0.05), 0.4)


def put(buf, x, t, g, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= buf.shape[0]:
        return
    m = min(len(x), buf.shape[0] - i)
    buf[i:i + m, 0] += x[:m] * g * (1 - max(pan, 0))
    buf[i:i + m, 1] += x[:m] * g * (1 + min(pan, 0))


def main():
    sj = json.loads((ROOT / "script" / "shots.json").read_text())
    total, shots = sj["film"], sj["shots"]
    wins = silence_windows()
    muted = lambda t: any(a <= t <= b for a, b, _ in wins)
    buf = np.zeros((int((total + 3) * SR), 2))
    ev = []

    def add(kind, t, x, g, pan=0.0):
        if t < 0 or muted(t):
            return
        put(buf, x, t, g, pan)
        ev.append(dict(t=round(t, 3), kind=kind))

    for k, s in enumerate(shots):
        a, r, t0, d = s["args"], s["recipe"], s["t0"], s["dur"]
        pan = (-0.3, 0.0, 0.3)[k % 3]
        rise = k % 2 == 0
        if r != "endplate":
            add("whoosh", t0 - 0.03, whoosh(0.26 if d > 0.8 else 0.18, 350 + 60 * (k % 5), 4500 + 300 * (k % 4), rise), 0.5, pan)
        if r == "slam" and s["args"].get("theme") in ("yellow",) or r == "stat" and a.get("fmt") != "i" and d > 1:
            add("impact", t0 + 0.04, impact(44 + 4 * (k % 4)), 0.7)
        if r == "stat":
            ct = min(0.7, max(0.35, d * 0.5))
            nt = int(ct / 0.045)
            for j in range(nt):
                add("tick", t0 + 0.05 + j * ct / nt * (0.6 + 0.4 * j / nt), tick(1500 + 40 * j), 0.28)
            add("hit", t0 + 0.05 + ct, impact(70), 0.35)
            if a.get("num") == "1000000000":
                add("bell", t0 + 0.05 + ct, bell(), 0.5)
        if r == "dots":
            n = int(a.get("n", 13))
            step = min(0.07, d * 0.6 / n)
            for j in range(n):
                add("pop", t0 + 0.06 + j * step, pop(420 + 30 * j), 0.45, -0.4 + 0.8 * j / n)
        if r == "phone":
            add("shutter", t0 + 0.35, shutter(), 0.7)
        if r == "collage":
            for j in range(15):
                add("pop", t0 + 0.04 * j, pop(600 + 25 * j), 0.28, -0.5 + j / 15)
        if r == "date":
            add("paper", t0, paper(), 0.7)
        if r == "postcard":
            for j in range(14):
                add("key", t0 + 0.3 + j * 0.09, tick(1100 + 90 * (j % 4)), 0.3)
        if r == "bars":
            for j in range(3):
                add("sweep", t0 + 0.1 + j * d * 0.25, sweep(0.45, 250 * (1 + j * 0.4), 1400 * (1 + j * 0.5)), 0.5)
        if r == "swap":
            add("thunk", t0 + 0.18, tick(300), 0.7)
            add("impact", t0 + 0.55, impact(52), 0.7)
        if r == "split":
            add("impact", t0 + 0.35, impact(46), 0.7)
        if r == "endplate":
            add("chime", t0 + 0.15, chime(), 0.8)
            add("impact", t0, impact(40), 0.8)
    sfx = buf[: int(total * SR)]
    STEM.mkdir(parents=True, exist_ok=True)
    sf.write(STEM / "sfx.wav", sfx.astype(np.float32), SR, subtype="PCM_24")
    sf.write(STEM / "room.wav", np.zeros((int(total * SR), 2), dtype=np.float32), SR, subtype="PCM_24")
    duck = [dict(t0=a, t1=b, gain_db=-80, targets=["music", "sfx"], why=w) for a, b, w in wins]
    (AUD / "cues.json").write_text(json.dumps(dict(cues=[], duck=duck), indent=1))
    (AUD / "sfx_events.json").write_text(json.dumps(sorted(ev, key=lambda e: e["t"]), indent=0))
    (AUD / "sfx").mkdir(exist_ok=True)
    c = Counter(e["kind"] for e in ev)
    lines = ["# Sound cues", "", "Generated by `scripts/make_sfx.py` from `script/shots.json`; each cue is placed on a cut or a motion beat. Times in `assets/audio/sfx_events.json`.",
             "All sounds are synthesized, no samples. Designed silences (music and sfx ducked):", ""]
    lines += [f"- {a:.2f} to {b:.2f} s: {w}" for a, b, w in wins]
    lines += ["", f"{len(ev)} events over {len(shots)} shots.", "", "| Cue kind | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in c.most_common()]
    (AUD / "sfx" / "CUES.md").write_text("\n".join(lines) + "\n")
    print(len(ev), "events", dict(c))


if __name__ == "__main__":
    main()
