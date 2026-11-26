#!/usr/bin/env python3
"""Pick the narrator voice by measurement: synthesize the same passage with candidate voices,
transcribe each with whisper small.en and compute word error rate vs the script text.
Also reports speech rate. Output: assets/audio/vo/voice_test.json (naturalness is judged by the
documentary-gravity prior: lower male voices first, then WER)."""
import json
import re
import difflib
import soundfile as sf
from common import ROOT, MODELS, SR, parse_beats, run
from make_vo import synth_beat, master_chain, fix

OUT = ROOT / "assets" / "audio" / "vo"
VOICES = ["bm_george", "am_michael", "af_heart"]


def norm(t):
    return re.findall(r"[a-z0-9']+", t.lower())


def main():
    from kokoro_onnx import Kokoro
    k = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    vo = parse_beats()[4]
    ref = norm(re.sub(r"\[[^\]]*\]", " ", vo))
    res = {}
    for v in VOICES:
        x = synth_beat(k, vo, v, 1.05)
        raw = OUT / f"_test_{v}_raw.wav"
        wav = OUT / f"_test_{v}.wav"
        sf.write(raw, x, SR)
        master_chain(raw, wav)
        run(["npx", "-y", "hyperframes@0.9.100", "transcribe", str(wav), "--json"], cwd=ROOT)
        tj = json.loads((OUT / "transcript.json").read_text())
        words = tj if isinstance(tj, list) else tj.get("words", tj)
        hyp = norm(" ".join((w.get("text") or w.get("word")) for w in words))
        sm = difflib.SequenceMatcher(None, ref, hyp)
        wer_proxy = 1 - sm.ratio()
        res[v] = dict(duration_s=round(len(x) / SR, 1), words_per_s=round(len(ref) / (len(x) / SR), 2),
                      mismatch=round(wer_proxy, 3))
        print(v, res[v], flush=True)
    (OUT / "voice_test.json").write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
