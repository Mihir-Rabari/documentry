#!/usr/bin/env python3
"""Music bed: composed and synthesized locally with numpy (original, no models, no samples, no license
restrictions), then arranged to the film's pacing curve and processed (reverb, high cut, fades) with ffmpeg.

  make_music.py gen        synthesize raw 20 s clips into assets/_raw/music/ (a few seconds, deterministic)
  make_music.py arrange    build assets/audio/music/music_bed.wav on the film timeline from vo_timing.json

Music never sits under the cold open until the last sentence, goes fully out for valley 1, and holds a
single sparse family for valley 2. The previous MusicGen-small bed (CC BY-NC weights) was replaced because
the film is meant for a monetized YouTube channel.
"""
import json
import sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from common import ROOT, MIX_SR, run

RAW = ROOT / "assets" / "_raw" / "music"
OUT = ROOT / "assets" / "audio" / "music"
CLIP_S = 20
HF = "/projects/sandbox/_ref/hf"

# family -> (description, number of clips)
FAMILIES = {
    "piano": ("sparse low plucked notes with long silences", 3),
    "drone": ("evolving low pad, slow swell", 3),
    "pulse": ("soft low heartbeat kick at 80 bpm with sub bass", 4),
    "strings": ("warm sustained chords, slow attack", 3),
    "tension": ("low drone with a dissonant cluster, slow tremolo", 3),
}
SR_G = 32000
HZ = lambda m: 440.0 * 2 ** ((m - 69) / 12)   # MIDI note to Hz


def _lp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="low", fs=SR_G, output="sos"), x)


def _pad(t, notes, detune=0.004, fc=900, tremolo=0.0, rng=None):
    """Sum of detuned saw-ish partials through a low-pass, with slow swell."""
    x = np.zeros_like(t)
    for m in notes:
        for d in (-detune, 0, detune):
            f = HZ(m) * (1 + d)
            ph = rng.uniform(0, 2 * np.pi)
            for h in (1, 2, 3, 4, 5):
                x += np.sin(2 * np.pi * f * h * t + ph * h) / h ** 1.6
    x = _lp(x, fc)
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t + rng.uniform(0, 6))
    if tremolo:
        x *= 1 - tremolo + tremolo * np.sin(2 * np.pi * 5.5 * t) ** 2
    return x


def _pluck(n, f, rng):
    t = np.arange(n) / SR_G
    x = sum(np.sin(2 * np.pi * f * k * t + rng.uniform(0, 1)) * np.exp(-t * (1.1 + 0.9 * k)) / k for k in range(1, 6))
    x *= np.minimum(1, t / 0.01)
    return x


def _synth(fam, i):
    rng = np.random.default_rng(1000 + 17 * i + len(fam))
    n = CLIP_S * SR_G
    t = np.arange(n) / SR_G
    # fixed key area: A minor, chord roots rotate with the clip index
    roots = [45, 41, 43]            # A2, F2, G2
    r = roots[i % 3]
    if fam == "drone":
        x = _pad(t, [r - 12, r, r + 7], 0.003, 500, 0, rng)
    elif fam == "strings":
        x = _pad(t, [r + 12, r + 15, r + 19, r + 24], 0.006, 1800, 0, rng)
        x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.12 * t + i)
    elif fam == "tension":
        x = _pad(t, [r - 12, r, r + 1, r + 6], 0.005, 700, 0.35, rng) * (0.4 + 0.6 * t / CLIP_S)
    elif fam == "pulse":
        x = _pad(t, [r - 12], 0.002, 260, 0, rng) * 0.8
        beat = 60.0 / 80
        for b in np.arange(0.2, CLIP_S - 0.5, beat):
            for off, g in ((0.0, 1.0), (0.28, 0.55)):
                k0 = int((b + off) * SR_G)
                m = min(int(0.4 * SR_G), n - k0)
                tk = np.arange(m) / SR_G
                f = 48 + 90 * np.exp(-tk * 28)
                x[k0:k0 + m] += g * 1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR_G) * np.exp(-tk * 9)
    else:  # piano: a few low notes, long silences
        x = np.zeros(n)
        seq = [r, r + 7, r + 12, r + 3, r + 10]
        times = np.cumsum(rng.uniform(2.6, 4.6, len(seq))) - 2.0
        for tm_, m in zip(times, seq):
            k0 = int(max(tm_, 0.3) * SR_G)
            if k0 >= n - SR_G:
                break
            nt = _pluck(min(int(5 * SR_G), n - k0), HZ(m), rng)
            x[k0:k0 + len(nt)] += nt
        x = _lp(x, 2500)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.5
    return x.astype(np.float32)


def gen():
    RAW.mkdir(parents=True, exist_ok=True)
    for fam, (_, n) in FAMILIES.items():
        for i in range(n):
            sf.write(RAW / f"{fam}-{i}.wav", _synth(fam, i), SR_G)
            print("clip", f"{fam}-{i}.wav", flush=True)


def load(fam, i):
    x, sr = sf.read(RAW / f"{fam}-{i}.wav", dtype="float32")
    x = resample_poly(x, MIX_SR, sr).astype(np.float32)
    # 1.5 s fades at clip edges so seams do not click
    n = int(1.5 * MIX_SR)
    x[:n] *= np.linspace(0, 1, n) ** 2
    x[-n:] *= np.linspace(1, 0, n) ** 2
    return x


def lay(film, fam, t0, t1, gain_db=0.0, start_idx=0, env=None):
    """Fill film[t0:t1] with consecutive clips of a family, crossfaded 4 s, with optional gain envelope."""
    nclips = FAMILIES[fam][1]
    t, i = t0, start_idx
    seg = np.zeros(int((t1 - t0) * MIX_SR) + MIX_SR * 30, dtype=np.float32)
    pos = 0
    xf = int(4 * MIX_SR)
    while pos < int((t1 - t0) * MIX_SR):
        x = load(fam, i % nclips)
        i += 1
        seg[pos:pos + len(x)] += x
        pos += len(x) - xf
    seg = seg[: int((t1 - t0) * MIX_SR)]
    g = 10 ** (gain_db / 20)
    e = np.ones(len(seg), dtype=np.float32) * g
    if env is not None:
        e *= np.interp(np.linspace(0, 1, len(seg)), env[0], env[1]).astype(np.float32)
    nf = int(2.5 * MIX_SR)
    e[:nf] *= np.linspace(0, 1, nf)
    e[-nf:] *= np.linspace(1, 0, nf)
    i0 = int(t0 * MIX_SR)
    film[i0:i0 + len(seg)] += seg * e


def arrange():
    tm = json.loads((ROOT / "assets" / "audio" / "vo" / "vo_timing.json").read_text())
    b = {int(k): v for k, v in tm["beats"].items()}
    total = tm["film_duration"]
    film = np.zeros(int((total + 2) * MIX_SR), dtype=np.float32)
    # section boundaries are the real beat starts
    s = {n: b[n]["start"] for n in b}
    e = {n: b[n]["end"] for n in b}
    title0, title1 = e[1] - 0.8, s[3] - 0.5            # last words of the cold open to the start of chapter 1
    lay(film, "piano", title0, s[3] + 8, -2, 0, env=([0, .25, 1], [.5, 1, .8]))
    lay(film, "drone", s[3] + 4, s[4] + 4, -4, 0, env=([0, 1], [.7, 1.0]))       # ch1 builds
    lay(film, "pulse", s[4] + 2, s[5] + 20, -3, 0)                                 # ch2 data
    lay(film, "pulse", s[5] + 20, s[6] - 0.5, -2, 2, env=([0, 1], [.9, 1.0]))      # ch3 machines
    # valley 1 (beat 6): no music at all
    lay(film, "strings", s[7] - 1.0, s[8] + 4, -5, 0, env=([0, .5, 1], [.8, 1, .9]))   # ch4 level
    lay(film, "strings", s[8] + 2, s[9] - 1.0, -5, 1)                              # ch5 argument
    lay(film, "tension", s[9] - 2.0, s[9] + 12, -2, 0)                             # ch6 approach
    lay(film, "tension", s[9] + 12, e[9] - 1.5, -4, 1, env=([0, 1], [.9, .6]))     # ducks away into the escape silence
    lay(film, "piano", s[10] + 6, e[10] - 7.5, -3, 1, env=([0, .5, 1], [.6, 1, .5]))   # valley 2: sparse
    # light mastering: remove sub rumble and codec fizz, add a soft room
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_raw_bed.wav"
    sf.write(tmp, film, MIX_SR, subtype="PCM_24")
    af = ("highpass=f=38,lowpass=f=11000,aecho=0.8:0.6:60|130:0.25|0.15,"
          "acompressor=threshold=-24dB:ratio=2:attack=60:release=400,alimiter=limit=0.9")
    run(["ffmpeg", "-y", "-i", str(tmp), "-af", af, "-ar", str(MIX_SR), "-ac", "1", str(OUT / "music_bed.wav")])
    tmp.unlink()
    print("music_bed.wav", total, "s")


if __name__ == "__main__":
    {"gen": gen, "arrange": arrange}[sys.argv[1] if len(sys.argv) > 1 else "arrange"]()
