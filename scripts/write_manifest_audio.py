#!/usr/bin/env python3
"""Record audio provenance in assets/MANIFEST.json and refresh script/CREDITS.md."""
import json
from common import ROOT
from fetch_images import write_credits, MANIFEST

m = json.loads(MANIFEST.read_text())
m["audio"] = [
    dict(file="assets/audio/vo/narration.wav", title="Narration (Kokoro-82M, voice bm_george, speed 1.16)", author="Generated locally with kokoro-onnx", license="Kokoro-82M weights: Apache-2.0", source_url="https://huggingface.co/hexgrad/Kokoro-82M"),
    dict(file="assets/audio/music/music_bed.wav", title="Music bed generated with MusicGen-small", author="Generated locally with facebook/musicgen-small", license="Model weights CC-BY-NC 4.0 (non-commercial); output used for this non-commercial film. Replace the bed before monetizing.", source_url="https://huggingface.co/facebook/musicgen-small"),
    dict(file="assets/audio/stems/*.wav", title="Sound design (sfx, room, pulse)", author="Synthesized by scripts/make_sfx.py", license="Original, no sampled files", source_url="scripts/make_sfx.py"),
]
MANIFEST.write_text(json.dumps(m, indent=2))
write_credits(m)
print("manifest audio entries written")
