#!/usr/bin/env python3
"""Music bed for "Twenty Minutes": original, sparse, composed in code with numpy (no models, no samples).

A low drone (A1 with a fifth and a soft octave, slowly breathing) and a slow sub pulse (one soft thump every
2.4 s). Tension builds only through the middle chapters: the pulse enters in beat 4, a high thin tone joins in beats
5 to 7 and the drone opens its filter, then everything relaxes. There is no melody. The bed is faded to nothing
under the key lines (common.silence_windows) and under the opening, so silence is part of the score.

  make_music.py   writes assets/audio/music/music_bed.wav (mono, 48 kHz) on the film timeline
"""
import json
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from common import ROOT, MIX_SR as SR, run, silence_windows

OUT = ROOT / "assets" / "audio" / "music"
RNG = np.random.default_rng(20261202)
HZ = lambda m: 440.0 * 2 ** ((m - 69) / 12)
PULSE = 2.4
# drone level and pulse level per beat id (0..1): tension in the middle only
DRONE = {1: 0.0, 2: 0.55, 3: 0.6, 4: 0.7, 5: 0.9, 6: 0.95, 7: 1.0, 8: 0.7, 9: 0.5}
PULSE_LVL = {1: 0, 2: 0, 3: 0, 4: 0.45, 5: 0.8, 6: 0.9, 7: 1.0, 8: 0.5, 9: 0}
HIGH = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0.5, 6: 0.8, 7: 1.0, 8: 0, 9: 0}


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def curve(beats, table, total, smooth=6.0):
    """Piecewise per-beat level, smoothed so chapters blend over several seconds."""
    n = int(total * SR)
    c = np.zeros(n)
    for b in beats:
        c[int(b["window"][0] * SR): int(b["window"][1] * SR)] = table[b["id"]]
    c[int(beats[-1]["window"][1] * SR):] = table[beats[-1]["id"]]
    k = int(smooth * SR)
    ker = np.hanning(k)
    ker /= ker.sum()
    return np.convolve(np.pad(c, (k, k), mode="edge"), ker, mode="same")[k:-k]


def silence_gain(total, wins, fade=1.8):
    n = int(total * SR)
    g = np.ones(n)
    for a, b, _ in wins:
        i, j = int(max(a, 0) * SR), int(min(b, total) * SR)
        f = int(fade * SR)
        g[i:j] = 0
        lo = max(i - f, 0)
        g[lo:i] = np.minimum(g[lo:i], np.linspace(1, 0, i - lo))
        hi = min(j + f, n)
        g[j:hi] = np.minimum(g[j:hi], np.linspace(0, 1, hi - j))
    return g


def main():
    tm = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())
    total = tm["film_duration"]
    beats = [dict(v, id=int(k)) for k, v in tm["beats"].items()]
    n = int(total * SR)
    t = np.arange(n) / SR
    dr, pl, hg = (curve(beats, tb, total) for tb in (DRONE, PULSE_LVL, HIGH))
    # drone: A1, E2 and A2, slightly detuned pairs, slow amplitude breathing, brightness follows tension
    y = np.zeros(n)
    for m, g in ((33, 1.0), (40, 0.45), (45, 0.5), (52, 0.18)):
        for det in (-0.0025, 0.0025):
            y += g * np.sin(2 * np.pi * HZ(m) * (1 + det) * t + RNG.uniform(0, 6.28))
    y *= 0.8 + 0.2 * np.sin(2 * np.pi * t / 17.0)
    dark, bright = lp(y, 180), lp(y, 700)
    mix = (dark * (1 - 0.6 * dr) + bright * 0.6 * dr) * dr
    # slow pulse: soft low thump every 2.4 s
    th = np.arange(int(1.6 * SR)) / SR
    thump = np.sin(2 * np.pi * (41 + 20 * np.exp(-th * 9)) * th) * np.exp(-th * 3.2) * np.minimum(1, th / 0.02)
    p = np.zeros(n)
    k = 0
    while k * PULSE * SR < n:
        i = int(k * PULSE * SR)
        seg = thump[: n - i]
        p[i:i + len(seg)] += seg * (0.35 if k % 2 else 0.55)
        k += 1
    mix += p * pl * 1.3
    # thin high tone (E5 pair), very quiet, only while tension is high
    hi = (np.sin(2 * np.pi * HZ(76) * t) + np.sin(2 * np.pi * HZ(76) * 1.004 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 9.0))
    mix += hi * hg * hg * 0.05
    # end card: the drone returns very softly after the last word and fades out
    last = tm["last_word_end"]
    tail = np.clip((t - (last + 0.8)) / 3.0, 0, 1) * np.clip((total - t) / 4.0, 0, 1)
    mix += lp(y, 160) * tail * 0.5
    wins = silence_windows()
    mix *= silence_gain(total, wins)
    mix[: int(1.0 * SR)] *= np.linspace(0, 1, int(1.0 * SR))
    # level: about -30 dBFS RMS where present (mix.py puts it a further 9 dB under the voice)
    rms = np.sqrt(np.mean(mix[mix != 0] ** 2)) + 1e-9
    mix = mix / rms * 10 ** (-30 / 20)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_raw_bed.wav"
    sf.write(tmp, np.clip(mix, -0.9, 0.9).astype(np.float32), SR, subtype="PCM_24")
    run(["ffmpeg", "-y", "-i", str(tmp), "-af", "highpass=f=28,lowpass=f=6000,aecho=0.8:0.6:700|1300:0.25|0.15", "-ar", str(SR), "-ac", "1", str(OUT / "music_bed.wav")])
    tmp.unlink()
    print("music_bed.wav %.1f s, silences %s" % (total, [(a, b) for a, b, _ in wins]))


if __name__ == "__main__":
    main()
