#!/usr/bin/env python3
"""Original music bed for the reel, composed in code with numpy (no models, no samples).

112 BPM, A minor. Drums (kick, clap, hats), a sub bass line, a plucked arpeggio and a soft pad. Intensity follows the
story beats (build in beats 2 to 4, hold, a riser into the turn at "But", full drive in beat 7, soft tail on the end
plate). The designed drop right before the turn (common.silence_windows) is ducked by mix.py.
Output: assets/audio/music/music_bed.wav (mono, 48 kHz) on the film timeline.
"""
import json
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from common import ROOT, MIX_SR as SR, run, _find

OUT = ROOT / "assets" / "audio" / "music"
RNG = np.random.default_rng(20261203)
BPM = 112
SPB = 60.0 / BPM
HZ = lambda m: 440.0 * 2 ** ((m - 69) / 12)
# per story beat: (drums, bass, arp, pad) levels 0..1
LV = {1: (0.5, 0.6, 0.0, 0.5), 2: (0.8, 0.8, 0.5, 0.5), 3: (0.9, 0.9, 0.7, 0.5), 4: (1.0, 1.0, 0.8, 0.5),
      5: (0.4, 0.8, 0.0, 0.8), 6: (1.0, 1.0, 0.9, 0.6), 7: (1.0, 1.0, 1.0, 0.7), 8: (0.7, 0.7, 0.6, 0.8)}


def bp(x, a, b):
    return sosfilt(butter(2, [a, min(b, SR / 2 - 200)], btype="band", fs=SR, output="sos"), x)


def lp(x, f):
    return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f):
    return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)


def put(buf, x, t, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf):
        return
    m = min(len(x), len(buf) - i)
    buf[i:i + m] += x[:m] * g


def kick():
    t = np.arange(int(0.35 * SR)) / SR
    return np.sin(2 * np.pi * (45 + 110 * np.exp(-t * 28)) * t) * np.exp(-t * 9)


def clap():
    t = np.arange(int(0.22 * SR)) / SR
    n = bp(RNG.standard_normal(len(t)), 1200, 5200)
    return n * (np.exp(-t * 22) + 0.6 * np.exp(-((t - 0.012) ** 2) * 9000)) * 0.9


def hat(open_=False):
    d = 0.16 if open_ else 0.045
    t = np.arange(int(d * SR)) / SR
    return hp(RNG.standard_normal(len(t)), 7000) * np.exp(-t * (30 if open_ else 110)) * 0.5


def pluck(m, d=0.32):
    t = np.arange(int(d * SR)) / SR
    y = sum(np.sin(2 * np.pi * HZ(m) * k * t) / k ** 1.3 for k in (1, 2, 3, 4))
    return lp(y, 3500) * np.exp(-t * 9) * np.minimum(1, t / 0.004)


def bass(m, d):
    t = np.arange(int(d * SR)) / SR
    y = np.sin(2 * np.pi * HZ(m) * t) + 0.35 * np.sin(2 * np.pi * HZ(m) * 2 * t)
    return np.tanh(y * 1.4) * np.exp(-t * 3.0) * np.minimum(1, t / 0.006)


def riser(d):
    t = np.arange(int(d * SR)) / SR
    n = RNG.standard_normal(len(t))
    out = np.zeros(len(t))
    for k in range(8):  # swept band-pass layers
        f0 = 300 + 5000 * (t / d) ** 2
        out += np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.01 * k)) / SR) * 0.1
    return (hp(n, 1500) * 0.35 + out) * (t / d) ** 1.8


def main():
    tm = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())
    words = json.loads((ROOT / "assets/audio/vo/words.json").read_text())
    total = tm["film_duration"]
    n = int(total * SR)
    beats = {int(k): v for k, v in tm["beats"].items()}

    def lvl(t, idx):
        for b, v in beats.items():
            if v["window"][0] <= t < (beats[b + 1]["window"][0] if b + 1 in beats else 1e9):
                return LV[b][idx]
        return 0.0

    drums, bs, arp, pad = (np.zeros(n) for _ in range(4))
    prog = [33, 33, 36, 31]            # A1 A1 C2 G1 (bar roots), one bar = 4 beats
    arp_notes = [57, 60, 64, 60, 69, 64, 60, 64]
    nb = int(total / SPB) + 1
    K, C, H, HO = kick(), clap(), hat(), hat(True)
    for i in range(nb):
        t = i * SPB
        bar, beat = divmod(i, 4)
        d_ = lvl(t, 0)
        if d_ > 0:
            if beat in (0, 1, 2, 3) and d_ >= 0.6:
                put(drums, K, t, 0.9 * d_)
            if beat in (1, 3) and d_ >= 0.8:
                put(drums, C, t, 0.55 * d_)
            put(drums, H, t + SPB / 2, 0.5 * d_)
            if d_ >= 0.8:
                put(drums, H, t + SPB / 4, 0.25 * d_)
                put(drums, H, t + 3 * SPB / 4, 0.25 * d_)
            if beat == 3 and d_ >= 0.8:
                put(drums, HO, t + SPB / 2, 0.4 * d_)
        b_ = lvl(t, 1)
        if b_ > 0:
            root = prog[bar % 4]
            put(bs, bass(root, SPB * 0.9), t, 0.8 * b_)
            put(bs, bass(root + (12 if beat % 2 else 0), SPB * 0.45), t + SPB / 2, 0.5 * b_)
        a_ = lvl(t, 2)
        if a_ > 0:
            for k in range(2):
                m = arp_notes[(i * 2 + k) % 8] + (prog[bar % 4] - 33)
                put(arp, pluck(m), t + k * SPB / 2, 0.5 * a_)
    # pad: slow chord per bar
    tt = np.arange(n) / SR
    padc = np.zeros(n)
    chords = [(45, 52, 57, 60), (45, 52, 57, 60), (48, 55, 60, 64), (43, 50, 55, 59)]
    bar_len = 4 * SPB
    for bi in range(int(total / bar_len) + 1):
        a0, a1 = int(bi * bar_len * SR), min(int((bi + 1) * bar_len * SR), n)
        if a0 >= n:
            break
        seg = tt[a0:a1]
        y = sum(np.sin(2 * np.pi * HZ(m) * seg) + np.sin(2 * np.pi * HZ(m) * 1.004 * seg) for m in chords[bi % 4]) / 8
        env = np.minimum(1, (seg - seg[0]) / 0.4) * np.minimum(1, (seg[-1] - seg) / 0.4)
        padc[a0:a1] = y * env
    padlv = np.interp(tt, [v["window"][0] for _, v in sorted(beats.items())], [LV[b][3] for b in sorted(beats)])
    pad = lp(padc, 1800) * padlv * 0.6
    # riser into the turn, impact on "But"
    tb = words[_find(words, "But the price moved")]["start"]
    put(drums, riser(2.2), tb - 2.4, 0.5)
    imp = kick() * 1.4 + lp(RNG.standard_normal(int(0.8 * SR)), 300)[:len(kick())] * 0.0
    put(drums, imp, tb, 1.0)
    # end plate: soft tail
    last = tm["last_word_end"]
    tail = np.clip((tt - last) / 0.3, 0, 1) * np.clip((total - tt) / 1.8, 0, 1)
    # sidechain-like pump on the pad and arp from the kick grid
    pump = 1 - 0.5 * np.exp(-((tt % SPB) / 0.18))
    mix = drums * 0.9 + bs * 0.9 + arp * 0.55 + pad * pump * 0.9
    mix *= 1 - 0.6 * (tt > last) * tail ** 0  # thin out after the last word
    mix[: int(0.15 * SR)] *= np.linspace(0, 1, int(0.15 * SR))
    mix[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
    rms = np.sqrt(np.mean(mix[mix != 0] ** 2)) + 1e-9
    mix = mix / rms * 10 ** (-27 / 20)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_raw_bed.wav"
    sf.write(tmp, np.clip(mix, -0.9, 0.9).astype(np.float32), SR, subtype="PCM_24")
    run(["ffmpeg", "-y", "-i", str(tmp), "-af", "highpass=f=30,lowpass=f=12000", "-ar", str(SR), "-ac", "1", str(OUT / "music_bed.wav")])
    tmp.unlink()
    print("music_bed.wav %.1f s at %d BPM" % (total, BPM))


if __name__ == "__main__":
    main()
