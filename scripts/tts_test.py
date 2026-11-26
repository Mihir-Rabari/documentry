"""Smoke test for local Kokoro TTS. Usage: tts_test.py [voice] [out.wav]"""
import sys, time, os
import soundfile as sf
from kokoro_onnx import Kokoro

REF = os.environ.get("MODELS_DIR", "/projects/sandbox/_ref/models")
voice = sys.argv[1] if len(sys.argv) > 1 else "af_heart"
out = sys.argv[2] if len(sys.argv) > 2 else "assets/audio/vo/_test.wav"
os.makedirs(os.path.dirname(out), exist_ok=True)
k = Kokoro(f"{REF}/kokoro-v1.0.onnx", f"{REF}/voices-v1.0.bin")
text = "In late twenty twenty two, a chatbot reached one hundred million users faster than any product in history."
t = time.time()
s, sr = k.create(text, voice=voice, speed=0.95, lang="en-us")
sf.write(out, s, sr)
print(f"{voice}: {len(s)/sr:.2f}s audio in {time.time()-t:.1f}s wall -> {out}")
