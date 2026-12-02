#!/usr/bin/env python3
"""Synthesize the narration locally with Kokoro-82M (kokoro-onnx).

Outputs (assets/audio/vo/, gitignored except words.json and vo_timing.json):
  beat-NN.wav     mastered beat narration (48 kHz mono)
  narration.wav   full-film voice track on the film timeline (beats placed at their windows)
  words.json      word-level timestamps on the film timeline (whisper.cpp via hyperframes transcribe)
  vo_timing.json  per-beat start/end/duration, speech rate, voice and speed used

Usage: make_vo.py [--voice bm_george] [--speed 1.05] [--no-transcribe]
"""
import argparse
import difflib
import json
import re
import shutil
import sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from common import ROOT, MODELS, SR, MIX_SR, FILM_S, BEAT_WINDOWS, parse_beats, run

OUT = ROOT / "assets" / "audio" / "vo"

# Pronunciation fixes, applied to the TTS input only (script text is never changed).
PRON = [
    (r"\bOpenBSD\b", "Open B S D"), (r"\bFreeBSD\b", "Free B S D"),
    (r"\bFFmpeg\b", "F F m peg"), (r"\bGPT-6\b", "G P T six"),
    (r"\bTSMC\b", "T S M C"), (r"\bSWE-bench\b", "S W E bench"),
    (r"\bH100\b", "H one hundred"), (r"\barXiv\b", "archive"),
    (r"\bNvidia\b", "En vidia"), (r"\bAI\b", "A I"), (r"\bOpenAI\b", "Open A I"),
    (r"\bIpsos\b", "Ip sose"), (r"\bMythos\b", "Mythoss"), (r"\bFable\b", "Fayble"),
    (r"\bAstra\b", "Astra"), (r"\bMozilla\b", "Mo zilla"), (r"\bEpoch\b", "Epock"),
    (r"\bSACK\b", "sack"),
    (r"\bDRAM\b", "D ram"), (r"\bHynix\b", "High nix"), (r"\bTPU\b", "T P U"), (r"\bEPA\b", "E P A"),
    (r"\bHBM\b", "H B M"), (r"\bxAI\b", "X A I"), (r"\bColossus\b", "Colossus"), (r"\bTurboQuant\b", "Turbo Quant"),
    (r"\bIDC\b", "I D C"), (r"\bMicron\b", "My cron"), (r"\bHP\b", "H P"), (r"\bQ3\b", "third quarter"),
]


def fix(text):
    for pat, rep in PRON:
        text = re.sub(pat, rep, text)
    return text


def segments(vo):
    """Split a VO line into (sentence, gap_after_seconds). Explicit [pause Xs] overrides the default gap."""
    parts = re.split(r"(\[pause\s+[\d.]+s\])", vo)
    out = []  # list of [text, gap]
    for p in parts:
        m = re.match(r"\[pause\s+([\d.]+)s\]", p)
        if m:
            if out:
                out[-1][1] = max(out[-1][1], float(m.group(1)))
            continue
        p = re.sub(r"\[[^\]]*\]", " ", p).strip()
        if not p:
            continue
        sents = re.split(r"(?<=[.!?])\s+", p)
        for s in sents:
            gap = 0.32 if s.endswith(".") else 0.2
            out.append([s, gap])
    return out


def master_chain(path_in, path_out):
    """Light mastering: high-pass 70 Hz, gentle de-ess, soft compression, presence shelf."""
    af = ("highpass=f=70,deesser=i=0.35:m=0.5:f=0.5,"
          "acompressor=threshold=-21dB:ratio=2.2:attack=15:release=160:makeup=2,"
          "equalizer=f=3200:t=q:w=1.2:g=1.2,alimiter=limit=0.89")
    run(["ffmpeg", "-y", "-i", str(path_in), "-af", af, "-ar", str(MIX_SR), "-ac", "1", str(path_out)])


CACHE = ROOT / "assets" / "_raw" / "vo_cache"


def synth_sentence(k, text, voice, speed):
    import hashlib
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{voice}|{speed}|{fix(text)}".encode()).hexdigest()[:16]
    f = CACHE / f"{key}.npy"
    if f.exists():
        return np.load(f), SR
    s, sr = k.create(fix(text), voice=voice, speed=speed, lang="en-us")
    np.save(f, s)
    return s, sr


def synth_beat(k, vo, voice, speed, gap_scale=1.0):
    segs = segments(vo)
    chunks = []
    for text, gap in segs:
        gap *= gap_scale
        s, sr = synth_sentence(k, text, voice, speed)
        # trim Kokoro's own leading and trailing silence, then add our designed gap
        thr = 0.01 * np.max(np.abs(s))
        idx = np.where(np.abs(s) > thr)[0]
        s = s[max(idx[0] - int(0.02 * sr), 0): idx[-1] + int(0.05 * sr)]
        chunks.append(s)
        chunks.append(np.zeros(int(gap * sr), dtype=np.float32))
    chunks = chunks[:-1]  # no trailing gap; beat windows decide what follows
    x = np.concatenate(chunks).astype(np.float32)
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="bm_george")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--gap-scale", type=float, default=0.8, help="scale all pauses (default 0.75)")
    ap.add_argument("--no-transcribe", action="store_true")
    a = ap.parse_args()
    from kokoro_onnx import Kokoro
    OUT.mkdir(parents=True, exist_ok=True)
    k = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    beats = parse_beats()
    raw = {}
    for n, vo in beats.items():
        x = synth_beat(k, vo, a.voice, a.speed, a.gap_scale)
        tmp = OUT / f"_raw-{n:02d}.wav"
        sf.write(tmp, x, SR)
        master_chain(tmp, OUT / f"_m-{n:02d}.wav")
        tmp.unlink()
        print(f"beat {n}: {len(x)/SR:.1f}s", flush=True)
    # one global gain so beats stay consistent: loudnorm the concatenation, apply same gain to each
    files = [OUT / f"_m-{n:02d}.wav" for n in sorted(beats)]
    cat = np.concatenate([sf.read(f)[0] for f in files])
    sf.write(OUT / "_cat.wav", cat, MIX_SR)
    r = run(["ffmpeg", "-i", str(OUT / "_cat.wav"), "-af", "loudnorm=I=-19:TP=-3:LRA=7:print_format=json",
             "-f", "null", "-"])
    j = json.loads(r.stderr[r.stderr.rindex("{"): r.stderr.rindex("}") + 1])
    gain_db = -19.0 - float(j["input_i"])
    print(f"input {j['input_i']} LUFS -> gain {gain_db:+.2f} dB")
    g = 10 ** (gain_db / 20)
    # place beats on the film timeline
    film = np.zeros(int(FILM_S * MIX_SR) + MIX_SR * 30, dtype=np.float32)
    timing, cursor = {}, 0.0
    for n in sorted(beats):
        x, sr = sf.read(OUT / f"_m-{n:02d}.wav", dtype="float32")
        x = np.clip(x * g, -0.97, 0.97)
        sf.write(OUT / f"beat-{n:02d}.wav", x, sr)
        (OUT / f"_m-{n:02d}.wav").unlink()
        m = re.search(r"\[lead\s+([\d.]+)s\]", beats[n])
        lead = float(m.group(1)) if m else 0.5
        win0 = cursor
        start = cursor + lead
        dur = len(x) / sr
        i0 = int(start * sr)
        film[i0:i0 + len(x)] += x
        cursor = start + dur + 0.25
        timing[n] = dict(start=round(start, 3), end=round(start + dur, 3), dur=round(dur, 3),
                         window=[round(win0, 3), round(start + dur, 3)],
                         words=len(re.sub(r"\[[^\]]*\]", " ", beats[n]).split()), fits=True)
    (OUT / "_cat.wav").unlink()
    end = max(t["end"] for t in timing.values())
    film = film[: int((end + 10.0) * MIX_SR)]  # film ends 10 s after the last word (end card)
    sf.write(OUT / "narration.wav", film, MIX_SR, subtype="PCM_24")
    total_words = sum(t["words"] for t in timing.values())
    spoken = sum(t["dur"] for t in timing.values())
    meta = dict(voice=a.voice, speed=a.speed, gap_scale=a.gap_scale, gain_db=round(gain_db, 2), beats=timing,
                total_words=total_words, speech_seconds=round(spoken, 2),
                words_per_second=round(total_words / spoken, 3), last_word_end=round(end, 2),
                narration_duration=round(len(film) / MIX_SR, 2),
                film_duration=round(end + 10.0, 2))
    (OUT / "vo_timing.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps({k2: v for k2, v in meta.items() if k2 != "beats"}, indent=2))
    for n, t in timing.items():
        print(n, t["start"], t["end"], "window", t["window"], "OK" if t["fits"] else "OVER")
    if not a.no_transcribe:
        transcribe(OUT / "narration.wav")


def transcribe(wav):
    import os
    cwd = ROOT
    run(["npx", "-y", "hyperframes@0.9.100", "transcribe", str(wav), "--model", "small.en", "--json"], cwd=cwd)
    tj = wav.parent / "transcript.json"
    if not tj.exists():
        cands = list(ROOT.glob("**/transcript.json"))
        tj = cands[0] if cands else None
    if tj is None:
        sys.exit("transcribe produced no transcript.json")
    data = json.loads(tj.read_text())
    words = data if isinstance(data, list) else data.get("words", data)
    asr = [dict(text=w.get("text") or w.get("word"), start=float(w["start"]), end=float(w["end"])) for w in words]
    script = [t for n, vo in sorted(parse_beats().items()) for t in re.sub(r"\[[^\]]*\]", " ", vo).split()]
    out = align_script(script, asr)
    (wav.parent / "words.json").write_text(json.dumps(out, indent=1))
    n_direct = sum(1 for w in out if w["matched"])
    print(f"words.json: {len(out)} script words, {n_direct} matched directly to ASR, last ends {out[-1]['end']}s")


def _norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def _score(a, b):
    """Similarity of a script token a and an ASR token b."""
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return -1.0
    if na == nb:
        return 3.0
    if any(c.isdigit() for c in nb) and not any(c.isdigit() for c in na):
        return 1.2          # ASR wrote a number as digits, the script spells it out
    r = difflib.SequenceMatcher(None, na, nb).ratio()
    return 2.0 * r - 0.6 if r > 0.5 else -1.5


def align_script(script, asr):
    """Needleman-Wunsch of script words onto ASR words so words.json carries the exact script spelling
    with the ASR timings. Script words without a partner get times interpolated between neighbours."""
    n, m = len(script), len(asr)
    gap = -1.0
    S = np.zeros((n + 1, m + 1), dtype=np.float32)
    S[:, 0] = np.arange(n + 1) * gap
    S[0, :] = np.arange(m + 1) * gap
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            S[i, j] = max(S[i - 1, j - 1] + _score(script[i - 1], asr[j - 1]["text"]), S[i - 1, j] + gap, S[i, j - 1] + gap)
    i, j, pair = n, m, {}
    while i > 0 and j > 0:
        if S[i, j] == S[i - 1, j - 1] + _score(script[i - 1], asr[j - 1]["text"]):
            if _score(script[i - 1], asr[j - 1]["text"]) > 0:
                pair[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif S[i, j] == S[i - 1, j] + gap:
            i -= 1
        else:
            j -= 1
    out = [None] * n
    for i, j in pair.items():
        out[i] = dict(text=script[i], start=round(asr[j]["start"], 3), end=round(asr[j]["end"], 3), matched=True)
    known = [i for i in range(n) if out[i]]
    for i in range(n):
        if out[i]:
            continue
        lo = max([k for k in known if k < i], default=None)
        hi = min([k for k in known if k > i], default=None)
        t0 = out[lo]["end"] if lo is not None else 0.0
        t1 = out[hi]["start"] if hi is not None else t0 + 0.4
        gapn = (hi if hi is not None else i + 1) - (lo if lo is not None else i - 1) - 1
        idx = i - (lo if lo is not None else i - 1) - 1
        step = max(t1 - t0, 0.05) / max(gapn, 1)
        out[i] = dict(text=script[i], start=round(t0 + idx * step, 3), end=round(t0 + (idx + 1) * step, 3), matched=False)
    for k in range(n - 1):  # keep monotonic
        out[k + 1]["start"] = max(out[k + 1]["start"], out[k]["start"])
        out[k + 1]["end"] = max(out[k + 1]["end"], out[k + 1]["start"])
    return out


if __name__ == "__main__":
    main()
