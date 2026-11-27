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

## Layout (initial notes)

`index.html` root, `compositions/` scenes, `assets/{images,fonts,audio/{vo,sfx,music}}`, `scripts/` generators, `renders/` (gitignored).

---

# The $50 Bug: What AI Actually Changed in 2026

A 7:05, 1920x1080, 30 fps documentary built with HyperFrames. Story: a 27 year old OpenBSD flaw was found by a model for under $50, and finding got cheap while checking did not. Everything is local: Kokoro voice, synthesized sound design, synthesized original music (numpy, no models), real photographs from Wikimedia Commons, charts drawn from Epoch AI and Stanford numbers (`scripts/comp_data.py`). Facts are as of 26 Nov 2026.

## Setup (one line)

`export PATH=/projects/sandbox/_ref/bin:$PATH` (static FFmpeg), then use the venv at `/projects/sandbox/_ref/venv` for Python; Node 22 for the CLI (`npx -y hyperframes@0.9.100`). Rebuild recipes for the tools are in "Environment" above.

## Regenerate

- Assets (images, voice, music, sfx, mix): `python3 scripts/build_assets.py`
- Composition (scenes are generated, edit the generators `scripts/scenes_{a,b,c}.py`, `comp_lib.py`): `python3 scripts/build_comp.py && scripts/apply_treatment.sh`
- Timing comes from `assets/audio/vo/words.json` (anchors by phrase) and `assets/audio/cues.json`, so a new voice take retimes the picture.

## Preview, check, render

```
npx -y hyperframes@0.9.100 preview
npx -y hyperframes@0.9.100 lint && npx -y hyperframes@0.9.100 check --json     # check takes about 6 minutes here (grade shaders)
npx -y hyperframes@0.9.100 snapshot --at 27,52,138.5 -o assets/_raw/snap
npx -y hyperframes@0.9.100 render --quality draft -o renders/draft.mp4
npx -y hyperframes@0.9.100 render --quality looks -o renders/ai-documentary.mp4
npx -y hyperframes@0.9.100 render --quality delivery -o renders/ai-documentary.mp4
npx -y hyperframes@0.9.100 render --docker --strict --quality delivery -o renders/ai-documentary.mp4
```

What was actually done in this sandbox: a single `looks` render ran at about 3 fps through the photo shots and passed the 30 minute tool limit, so `scripts/render_segments.sh 0 14` rendered fifteen 30 s segments (`--quality looks --workers 4 --start S --end E`, last segment 420 to 425.21 s, 12,756 frames total), then:

```
ffmpeg -f concat -safe 0 -i renders/seg/list.txt -c copy renders/video-only.mp4
ffmpeg -i renders/video-only.mp4 -i assets/audio/mix/master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -t 425.2 renders/ai-documentary.mp4
```

The final audio is the AAC encode of `assets/audio/mix/master.wav` (the HyperFrames renderer's own mix of the three stems was used only inside the segments). `delivery` quality and `--docker --strict` were not run: no Docker daemon, and time.

Measured on `renders/ai-documentary.mp4`: 1920x1080, 30/1 fps, 425.2 s, 12,756 frames, H.264 + AAC, 140 MB; ebur128 -15.0 LUFS integrated, true peak -1.5 dBFS, LRA 1.2 LU. The MP4 is not committed.

## Chapters (YouTube)

See `script/CHAPTERS.txt`. Title options, description, tags and credits: `script/YOUTUBE.md`.

```
0:00 The bug
0:44 The line
1:42 The year
2:42 The machines
3:28 The power
3:41 The work
4:45 The rules
5:26 The escape
6:22 The check
```

## Folder map

- `index.html` root with 10 scene hosts and 3 audio lanes (voice, music, sfx stems); `compositions/*.html` generated scenes (cold, title, ch1 to ch6, v1, v2)
- `scripts/` generators: `build_comp.py`, `comp_lib.py`, `comp_data.py` (real series), `scenes_*.py`, asset pipeline, `render_segments.sh`, `apply_treatment.sh`, `show_check.py`, `shot_times.py`
- `script/` SCRIPT, SOURCES, SPEC, STORYBOARD, YOUTUBE, CHAPTERS, CREDITS; `assets/` images, code excerpts, audio (wavs gitignored); `REVIEW.md` review notes

## Tool and model choices

HyperFrames for the render contract and seekable GSAP timelines. Kokoro-82M (bm_george, speed 1.16) because heavier open TTS runs far below real time on CPU. Sound is synthesized from physical models so no stock whooshes or dings exist. A numpy-synthesized original bed (replaced MusicGen-small, whose CC BY-NC weights block monetization). Picture is evidence plates on concrete, hard cuts on spoken words, camera moves only on photographs, one orange element per shot. The sound mix has one riser and one impact, at "broken out".

## Deviations from SPEC

- No end card (SPEC rule 8): credits are small on-screen source lines per photo and the description.
- Text orange is `#DA3A0A` (contrast), shapes `#FF4B1F`.
- Fonts are the bundled League Gothic, Roboto and IBM Plex Mono resolved by name; nothing in `assets/fonts`.
- Every shot has a 1.2% scale drift to avoid frozen frames; the cold open and title cut at the sound-timed 34.56 s, not the old storyboard time.
- Shots 7 and 8 of the storyboard are one shot. Sound is three stems, not one `<audio>` per cue.

## Not verified / limitations

- Audio was judged by measurement (LUFS, true peak, spectrogram), never listened to. The voice, music and effects may sound worse than the numbers suggest, and the synthesized bed is simple pads, plucks and a soft pulse.
- Music is original numpy synthesis (`scripts/make_music.py`), so the upload can be monetized. The earlier MusicGen-small bed was removed because its weights are CC BY-NC.
- The highlighted OpenBSD line (`if (SEQ_LT(sack.start, tp->snd_una))`, line 2486 of current master) is my reading of the start-of-range check described by Anthropic, shown as it stands in patched master. I did not diff it against the errata. The FFmpeg and FreeBSD excerpts are plain context code, not the buggy lines.
- Numbers company-reported (48% vs 0%, Critical threshold, $50 run) are marked as such on screen. The capex and cash flow lines use Epoch's slopes; their vertical positions are illustrative and labelled so.
- Sources that can go stale before upload: Epoch hub numbers (updated 2026-11-23), the capex crossing fit, EU AI Act dates, the Stanford canaries revision. Re-check `script/SOURCES.md` items 1 to 12 on the upload day.
- Photographs are CC BY, CC BY-SA, CC0 or public domain with source lines on screen; the CC BY-SA ones need the credit list in the description. No fair-use material is used. Code excerpts keep their licences (BSD, LGPL-2.1+).
- No images were found for breadline, typing pool, switchboard, lecture hall, barbed wire, lockpicking, proofreading; those moments are type and data shots.
- The 1,000 and 10,000 square graphics are counts drawn from the numbers, not data series; the people grids are illustrations (labelled).
- Thumbnail (`$50` plus the code line) is specified but not made. The SRT is not generated.
- `delivery` quality, `--docker --strict` and a full-length single-process render were not run. The per-frame look was checked on 15 decoded frames and 65 snapshots, not frame by frame.
