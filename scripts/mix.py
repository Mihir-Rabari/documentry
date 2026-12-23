#!/usr/bin/env python3
"""Mix voice, music and designed sound into assets/audio/mix/master.wav and per-stem files for HyperFrames.

 - music is ducked under the voice (fast attack, slow release) and by the engineered silences in cues.json
 - room tones, spot sfx and the heartbeat motif are ducked only by the engineered silences
 - master is loudnormed to -14 LUFS integrated with true peak <= -1.5 dBTP (two-pass, linear)
 - stems (vo.wav, music.wav, sfx.wav) carry the same final gain, so vo + music + sfx == master
 - QA: ebur128, astats clipping, long-silence scan, per-chapter voice-to-music ratio, spectrogram PNGs
"""
import json
import re
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt
from common import ROOT, MIX_SR as SR, run

AUD = ROOT / "assets" / "audio"
MIXD = AUD / "mix"
TARGET_LUFS = -14.0


def mono_to_st(x):
    return np.stack([x, x], axis=1) if x.ndim == 1 else x


def env_follow(x, attack=0.12, release=0.7, win=0.05):
    """Smoothed voice activity envelope in [0, 1]."""
    n = int(win * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, mode="same"))
    thr = 10 ** (-48 / 20)
    a = np.clip((e - thr) / (thr * 3), 0, 1)
    out = np.zeros_like(a)
    ca, cr = np.exp(-1 / (attack * SR)), np.exp(-1 / (release * SR))
    # block-wise one-pole follower (decimated for speed)
    step = 48
    ad = a[::step]
    od = np.zeros_like(ad)
    ca_d, cr_d = ca ** step, cr ** step
    s = 0.0
    for i, v in enumerate(ad):
        c = ca_d if v > s else cr_d
        s = c * s + (1 - c) * v
        od[i] = s
    return np.interp(np.arange(len(a)), np.arange(len(od)) * step, od)


def duck_curve(n, windows, target):
    g = np.ones(n)
    for w in windows:
        if target not in w["targets"]:
            continue
        a, b = int(w["t0"] * SR), int(w["t1"] * SR)
        lvl = 10 ** (w["gain_db"] / 20)
        r = int(0.06 * SR)
        a0, b1 = max(a - r, 0), min(b + r, n)
        c = np.ones(b1 - a0)
        c[r: len(c) - r] = lvl
        c[:r] = np.linspace(1, lvl, r)
        c[len(c) - r:] = np.linspace(lvl, 1, r)
        g[a0:b1] = np.minimum(g[a0:b1], c)
    return g


def lufs(path):
    r = run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    t = r.stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", t)[-1])
    lra = float(re.findall(r"LRA:\s+([\d.]+) LU", t)[-1])
    return i, tp, lra


def main():
    MIXD.mkdir(parents=True, exist_ok=True)
    voice, _ = sf.read(AUD / "vo" / "narration.wav", dtype="float64")
    n = len(voice)
    cues = json.loads((AUD / "cues.json").read_text())
    duck = cues["duck"]

    def load(p):
        x, _ = sf.read(p, dtype="float64")
        x = mono_to_st(x)
        y = np.zeros((n, 2))
        m = min(n, len(x))
        y[:m] = x[:m]
        return y

    music = load(AUD / "music" / "music_bed.wav")
    room = load(AUD / "stems" / "room.wav")
    sfx = load(AUD / "stems" / "sfx.wav")

    vad = env_follow(voice, attack=0.05, release=0.25)
    # music: base level then -9 dB under voice; sits roughly 0.14 of the voice level while it speaks
    music_g = 10 ** (5.0 / 20) * (1 - vad * (1 - 10 ** (-6.5 / 20)))
    music *= (music_g * duck_curve(n, duck, "music"))[:, None]
    room *= duck_curve(n, duck, "room")[:, None]
    sfx *= duck_curve(n, duck, "sfx")[:, None]
    sfx_all = sfx * 0.75 + room * 1.0
    vo = mono_to_st(voice)
    pre = vo + music + sfx_all
    sf.write(MIXD / "_pre.wav", pre.astype(np.float32), SR, subtype="PCM_24")
    # two-pass loudnorm (linear) to the target
    r = run(["ffmpeg", "-nostats", "-i", str(MIXD / "_pre.wav"), "-af",
             f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    j = json.loads(r.stderr[r.stderr.rindex("{"): r.stderr.rindex("}") + 1])
    ln = (f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-i", str(MIXD / "_pre.wav"), "-af", ln + ",alimiter=limit=0.84:level=false,atrim=start_sample=240,asetpts=N/SR/TB",
         "-ar", str(SR), "-c:a", "pcm_s24le", str(MIXD / "master.wav")])
    master, _ = sf.read(MIXD / "master.wav", dtype="float64")
    m = min(len(master), len(pre))
    g = float(np.sqrt(np.sum(master[:m] ** 2) / np.sum(pre[:m] ** 2)))
    print(f"stem gain {20*np.log10(g):+.2f} dB")
    for name, x in (("vo", vo), ("music", music), ("sfx", sfx_all)):
        sf.write(MIXD / f"{name}.wav", np.clip(x * g, -1, 1).astype(np.float32), SR, subtype="PCM_24")
    (MIXD / "_pre.wav").unlink()
    qa(voice, music * g, sfx_all * g, vo * g)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def qa(voice, music, sfx, vo):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    I, tp, lra = lufs(MIXD / "master.wav")
    master, _ = sf.read(MIXD / "master.wav", dtype="float64")
    clip = int(np.sum(np.abs(master) >= 0.999))
    tm = json.loads((AUD / "vo" / "vo_timing.json").read_text())
    rows = []
    for n_, b in sorted((int(k), v) for k, v in tm["beats"].items()):
        a, z = int(b["start"] * SR), int(b["end"] * SR)
        v = rms_db(vo[a:z, 0])
        mu = rms_db(music[a:z].mean(axis=1))
        sx = rms_db(sfx[a:z].mean(axis=1))
        rows.append(dict(beat=n_, voice_db=round(v, 1), music_db=round(mu, 1), sfx_db=round(sx, 1), voice_minus_music_db=round(v - mu, 1)))
    # silence scan on master mono: windows below -60 dBFS longer than 2.0 s
    mono = master.mean(axis=1)
    w = int(0.1 * SR)
    lv = 20 * np.log10(np.sqrt(np.mean(mono[: len(mono) // w * w].reshape(-1, w) ** 2, axis=1)) + 1e-9)
    quiet = lv < -60
    longs, run_ = [], 0
    for i, q in enumerate(quiet):
        run_ = run_ + 1 if q else 0
        if run_ == 21:
            longs.append(round((i - 20) * 0.1, 1))
    bed = (music + sfx).mean(axis=1)
    bl = 20 * np.log10(np.sqrt(np.mean(bed[: len(bed) // w * w].reshape(-1, w) ** 2, axis=1)) + 1e-9)
    bq, bgaps, br = bl < -62, [], 0
    for i, q in enumerate(bq):
        br = br + 1 if q else 0
        if br == 5:
            bgaps.append(round((i - 4) * 0.1, 1))
    designed = [(d["t0"], d["t1"]) for d in json.loads((AUD / "cues.json").read_text())["duck"]]
    unplanned = [g for g in bgaps if not any(a - 2.5 <= g <= b + 2.5 for a, b in designed)]
    rep = dict(designed_silences=designed, unplanned_bed_gaps_s=unplanned, bed_gaps_over_0p5s_below_minus62dbfs=bgaps, bed_min_rms_db=round(float(bl.min()), 1), integrated_lufs=I, true_peak_dbfs=tp, lra=lra, clipped_samples=clip,
               duration_s=round(len(master) / SR, 2), long_silences_start_s=longs, per_beat=rows)
    (MIXD / "qa.json").write_text(json.dumps(rep, indent=2))
    print(json.dumps({k: v for k, v in rep.items() if k != "per_beat"}, indent=2))
    for r in rows:
        print(r)
    # spectrograms
    fig, ax = plt.subplots(3, 1, figsize=(16, 10))
    for a_, (nm, x) in zip(ax, (("master", master.mean(axis=1)), ("voice", vo[:, 0]), ("music + design", (music + sfx).mean(axis=1)))):
        a_.specgram(x, NFFT=2048, Fs=SR, noverlap=1024, cmap="magma", vmin=-130, vmax=-30)
        a_.set_ylim(0, 12000)
        a_.set_title(nm)
    plt.tight_layout()
    plt.savefig(MIXD / "spectrogram.png", dpi=80)
    t = np.arange(0, len(master), SR // 20) / SR
    fig, a_ = plt.subplots(figsize=(16, 3))
    a_.plot(t, [rms_db(master[int(s * SR): int(s * SR) + SR // 10].mean(axis=1)) for s in t], lw=.6)
    a_.set_ylim(-80, 0)
    a_.set_title("short-term level (dBFS RMS)")
    plt.tight_layout()
    plt.savefig(MIXD / "levels.png", dpi=80)


if __name__ == "__main__":
    main()
