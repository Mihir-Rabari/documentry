#!/usr/bin/env python3
"""Music bed for "The Hungry Machine": original, composed in code with numpy (no models, no samples, no licence limits).

A driving, continuous bed in A minor at 108 BPM on a fixed bar grid: sub pulse and kick, 16th-note pluck arpeggio,
hats, backbeat clap, pad swells. Intensity follows the film's pacing curve (beat windows in vo_timing.json), the
chord loop is Am - F - C - G (two beats each... see CHORDS). There is no silence anywhere: sections change by adding or
removing layers, never by stopping. Chapter changes get a one-bar filter-open build.

  make_music.py            writes assets/audio/music/music_bed.wav (mono, 48 kHz) on the film timeline
"""
import json
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from common import ROOT, MIX_SR as SR, run

OUT = ROOT / "assets" / "audio" / "music"
BPM = 108.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
RNG = np.random.default_rng(20261129)
HZ = lambda m: 440.0 * 2 ** ((m - 69) / 12)

# chord roots (MIDI) and triad intervals, one chord per two bars
CHORDS = [(45, (0, 3, 7)), (41, (0, 4, 7)), (48, (0, 4, 7)), (43, (0, 4, 7))]

# intensity 0..1 per beat id (film pacing curve)
INTENSITY = {1: 0.55, 2: 0.95, 3: 0.6, 4: 0.7, 5: 0.78, 6: 0.88, 7: 1.0, 8: 0.72, 9: 0.6}


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def bp(x, a, b, order=2):
    return sosfilt(butter(order, [a, b], btype="band", fs=SR, output="sos"), x)


def add(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n] * g


def kick():
    t = np.arange(int(0.42 * SR)) / SR
    f = 44 + 120 * np.exp(-t * 38)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8.5)
    y[: int(0.004 * SR)] += RNG.standard_normal(int(0.004 * SR)) * 0.4
    return np.tanh(y * 1.6)


def hat(open_=False):
    d = 0.18 if open_ else 0.04
    n = RNG.standard_normal(int(d * SR))
    return hp(n, 7500) * np.exp(-np.arange(len(n)) / SR * (14 if open_ else 90))


def clap():
    n = RNG.standard_normal(int(0.22 * SR))
    t = np.arange(len(n)) / SR
    env = np.exp(-t * 22) + 0.6 * np.exp(-((t - 0.012) % 0.02) * 400) * (t < 0.05)
    return bp(n, 1100, 3800) * env + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28) * 0.4


def pluck(f, d=0.32):
    t = np.arange(int(d * SR)) / SR
    y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 6)) * np.exp(-t * 11)
    y *= np.minimum(1, t / 0.003)
    return lp(y, 4200)


def sub(f, d):
    t = np.arange(int(d * SR)) / SR
    y = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    return np.tanh(y * 1.3) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03)


def pad(notes, d):
    t = np.arange(int(d * SR)) / SR
    y = np.zeros_like(t)
    for m in notes:
        for det in (-0.004, 0.0, 0.004):
            f = HZ(m) * (1 + det)
            ph = RNG.uniform(0, 6.28)
            y += sum(np.sin(2 * np.pi * f * k * t + ph * k) / k ** 1.5 for k in range(1, 5))
    y = lp(y, 1400)
    y *= np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 0.8)
    return y / (np.max(np.abs(y)) + 1e-9)


def build(total, beats):
    n = int((total + 3) * SR)
    L = {k: np.zeros(n) for k in ("kick", "sub", "hat", "clap", "arp", "pad")}
    # intensity curve sampled per bar from beat windows
    def inten(t):
        for b in beats:
            if b["window"][0] <= t < (b["window"][1] + 0.3):
                return INTENSITY[b["id"]]
        return 0.6
    kk, hh_c, hh_o, cl = kick(), hat(), hat(True), clap()
    nbars = int(total / BAR) + 2
    for bar in range(nbars):
        t0 = bar * BAR
        lvl = inten(t0)
        root, tri = CHORDS[(bar // 2) % 4]
        notes = [root + 12 + i for i in tri]
        if bar % 2 == 0:
            add(L["pad"], pad([root + 12 + i for i in tri] + [root + 24], 2 * BAR + 0.5), t0, 0.5)
        # sub: root on beat 1 and the "and" of 3
        add(L["sub"], sub(HZ(root - 12), BEAT * 1.4), t0, 0.9)
        add(L["sub"], sub(HZ(root - 12 + (7 if bar % 4 == 3 else 0)), BEAT * 0.9), t0 + 2.5 * BEAT, 0.7)
        for q in range(4):
            tq = t0 + q * BEAT
            if lvl >= 0.5:
                add(L["kick"], kk, tq, 0.95 if q % 2 == 0 else 0.7)
            else:
                add(L["kick"], kk, tq, 0.5 if q == 0 else 0.0)
            if lvl >= 0.7 and q in (1, 3):
                add(L["clap"], cl, tq, 0.5)
            for e in range(2):
                te = tq + e * BEAT / 2
                if lvl >= 0.5:
                    add(L["hat"], hh_o if e == 1 else hh_c, te, 0.28 if e == 1 else 0.22)
                if lvl >= 0.85:
                    add(L["hat"], hh_c, te + BEAT / 4, 0.14)
            for s in range(4):
                ts = tq + s * BEAT / 4
                idx = (q * 4 + s)
                pat = [0, 2, 1, 2, 0, 2, 1, 3][idx % 8]
                note = notes[pat % 3] + (12 if pat == 3 else 0)
                gate = 1.0 if s % 2 == 0 else (0.0 if lvl < 0.7 else 0.55)
                if idx % 8 == 5 and lvl < 0.7:
                    gate = 0.0
                if gate > 0:
                    add(L["arp"], pluck(HZ(note + 12)), ts, 0.38 * gate * (0.6 + 0.4 * lvl))
    gains = dict(kick=0.9, sub=0.85, hat=0.55, clap=0.55, arp=0.8, pad=0.55)
    mix = sum(L[k] * gains[k] for k in L)
    # sidechain feel: duck pad, sub and arp 6 dB on each kick
    env = np.ones(n)
    kt = np.arange(int(0.22 * SR)) / SR
    dip = 1 - 0.5 * np.exp(-kt * 14)
    for bar in range(nbars):
        for q in range(4):
            i = int((bar * BAR + q * BEAT) * SR)
            if i + len(dip) < n:
                env[i:i + len(dip)] = np.minimum(env[i:i + len(dip)], dip)
    soft = (L["pad"] * gains["pad"] + L["sub"] * gains["sub"] + L["arp"] * gains["arp"]) * env
    mix = soft + (L["kick"] * gains["kick"] + L["hat"] * gains["hat"] + L["clap"] * gains["clap"])
    return mix


def main():
    tm = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())
    total = tm["film_duration"]
    beats = [dict(v, id=int(k)) for k, v in tm["beats"].items()]
    x = build(total, beats)
    x = x[: int(total * SR)]
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    # fade in 0.4 s, out 3 s so the end card does not cut off
    x[: int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))
    x[-int(3 * SR):] *= np.linspace(1, 0.35, int(3 * SR))
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_raw_bed.wav"
    sf.write(tmp, x.astype(np.float32), SR, subtype="PCM_24")
    af = ("highpass=f=32,lowpass=f=13000,aecho=0.8:0.5:90|180:0.22|0.12,"
          "acompressor=threshold=-20dB:ratio=2.2:attack=20:release=200,alimiter=limit=0.9")
    run(["ffmpeg", "-y", "-i", str(tmp), "-af", af, "-ar", str(SR), "-ac", "1", str(OUT / "music_bed.wav")])
    tmp.unlink()
    print("music_bed.wav", total, "s")


if __name__ == "__main__":
    main()
