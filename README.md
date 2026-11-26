# AI documentary (HyperFrames)

A 7 minute YouTube documentary about AI, built with HyperFrames (HTML + paused GSAP timelines rendered to MP4). 1920x1080, 30 fps. CLI pinned: `npx -y hyperframes@0.9.100`.

## Environment (sandbox notes)

`~/.local/bin` and other PATH dirs are read-only, so tools live outside the project in `/projects/sandbox/_ref` (not committed) and every shell must export:

```
export PATH=/projects/sandbox/_ref/bin:$PATH      # static ffmpeg 7.0.2 + ffprobe
PY=/projects/sandbox/_ref/venv/bin/python         # venv with kokoro-onnx, soundfile
MODELS_DIR=/projects/sandbox/_ref/models          # kokoro-v1.0.onnx, voices-v1.0.bin
```

`/tmp` is wiped between tool calls; keep state in the project or `_ref`. To rebuild the tools:

- FFmpeg: `https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz`, copy `ffmpeg` and `ffprobe` into `_ref/bin`.
- Python: `python -m venv _ref/venv && _ref/venv/bin/pip install kokoro-onnx soundfile`.
- Kokoro models: `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [kokoro-onnx model-files-v1.0 release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0).
- Chrome: `npx -y hyperframes@0.9.100 browser ensure` (cached in `~/.cache/hyperframes`).
- Whisper: `hyperframes transcribe` builds/downloads whisper-cpp and `small.en` on first use (works, no extra setup).

`doctor --json` passes for FFmpeg, FFprobe, Chrome. Docker daemon is not running (not needed).

## Voice choice

Kokoro-82M (ONNX, CPU) runs about 3x faster than real time on 8 cores (6.5 to 7.4 s of speech in 2 to 3.7 s) with af_heart, am_michael and bm_george all producing clean output. Heavier open models (F5-TTS, Chatterbox, Kyutai TTS) need a GPU or run far slower than real time on CPU, and a 7 minute script needs many regenerations, so Kokoro is the chosen primary voice. Piper is lower quality. No fallback is needed beyond swapping Kokoro voices. Voice is judged by measurement only (nobody can listen in this sandbox): check duration, peak and loudness with `hyperframes audio`.

Smoke test: `$PY scripts/tts_test.py am_michael assets/audio/vo/_test_am_michael.wav`.

## Word timestamps

`npx -y hyperframes@0.9.100 transcribe <wav> --json` (whisper-cpp, `small.en`) returned correct word-level timings on the test line (15 words, 7.04 s). It writes `transcript.json` next to the input.

## Render speed

Smoke render (`--quality draft`, 3 s, one text clip, 1920x1080 30 fps, 3 workers, software GPU): 2.7 s render time, 4.7 s wall including CLI startup. That is a trivial scene, about 65 s of video per minute of wall time at best. Real scenes with images and heavier effects will be slower, so benchmark a representative scene before the full 420 s render and run it detached with a log.

## Fonts

Bundled by name: Inter, Montserrat, Outfit, Nunito, Oswald, League Gothic, Archivo Black, Space Mono, IBM Plex Mono, JetBrains Mono, EB Garamond, Playfair Display, Source Code Pro, Noto Sans JP, Roboto, Open Sans and more (see `skills/hyperframes/references/format.md`). Any other family needs `@font-face` to `assets/fonts/`.

## Layout

`index.html` root, `compositions/` scenes, `assets/{images,fonts,audio/{vo,sfx,music}}`, `scripts/` generators, `renders/` (gitignored).
