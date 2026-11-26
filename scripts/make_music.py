#!/usr/bin/env python3
"""Music bed: generated locally with MusicGen-small (facebook/musicgen-small, CC-BY-NC weights, see README),
then arranged to the film's pacing curve and processed (reverb, high cut, fades) with ffmpeg.

  make_music.py gen        generate raw 20 s clips into assets/_raw/music/ (slow: about 60 s per clip on 8 CPU cores, resumable)
  make_music.py arrange    build assets/audio/music/music_bed.wav on the film timeline from vo_timing.json

Music never sits under the cold open until the last sentence, goes fully out for valley 1, and holds a
single sparse family for valley 2. The clips are prompts of mood (no named artists), seeds are fixed.
"""
import json
import sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from common import ROOT, MIX_SR, run

RAW = ROOT / "assets" / "_raw" / "music"
OUT = ROOT / "assets" / "audio" / "music"
CLIP_S = 20
HF = "/projects/sandbox/_ref/hf"

# family -> (prompt, number of clips)
FAMILIES = {
    "piano": ("sparse felt piano, single low notes with long silences, dark, intimate, minimal, slow, reverb, no drums", 3),
    "drone": ("dark ambient drone, evolving low pad, slow swell, minimal, cinematic documentary underscore, no drums", 3),
    "pulse": ("minimal dark electronic pulse, steady soft low heartbeat kick, deep sub bass, restrained, hypnotic, no melody, 80 bpm", 4),
    "strings": ("warm sustained cello and strings, subdued, contemplative, slow chords, documentary underscore, no drums", 3),
    "tension": ("tense low strings and sub drone slowly building, dissonant, ominous, cinematic suspense, no drums", 3),
}


def gen():
    import torch
    import os
    os.environ.setdefault("HF_HOME", HF)
    from transformers import AutoProcessor, MusicgenForConditionalGeneration
    torch.set_num_threads(8)
    RAW.mkdir(parents=True, exist_ok=True)
    proc = AutoProcessor.from_pretrained("facebook/musicgen-small")
    model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
    sr = model.config.audio_encoder.sampling_rate
    for fam, (prompt, n) in FAMILIES.items():
        for i in range(n):
            f = RAW / f"{fam}-{i}.wav"
            if f.exists():
                continue
            torch.manual_seed(1000 + 17 * i + len(fam))
            inp = proc(text=[prompt], padding=True, return_tensors="pt")
            out = model.generate(**inp, max_new_tokens=CLIP_S * 50, do_sample=True, guidance_scale=3.0, top_k=250)
            sf.write(f, out[0, 0].numpy(), sr)
            print("clip", f.name, flush=True)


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
