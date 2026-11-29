# The Hungry Machine (HyperFrames documentary, take 2)

About 415 s, 1920x1080, 30 fps. Story: what AI costs to run, in power, chips, memory and water. Facts as of 2026-11-29. Pipeline reused from `../ai-documentary`; read its README Environment section for tool setup.

```
export PATH=/projects/sandbox/_ref/bin:$PATH
export HF_HOME=/projects/sandbox/_ref/hf MPLCONFIGDIR=/projects/sandbox/_ref/mpl
python3 scripts/build_assets.py        # photos, voice, word timings, shots.json, music, sfx, mix
```

## How the film is driven

- `script/SCRIPT.md` holds narration and `[S recipe|key:value]` shot markers. `scripts/shots.py` resolves them against `assets/audio/vo/words.json` into `script/shots.json` (120 shots, 1.5 to 5.8 s) and `script/STORYBOARD.md`.
- `scripts/make_sfx.py` reads `shots.json` and puts a sound on every motion event (about 1,700 events). `scripts/make_music.py` writes a continuous 108 BPM bed. `scripts/mix.py` mixes to -15 LUFS and runs gap checks (`assets/audio/mix/qa.json`).
- Composition build (FEAT-002) and captions plus render (FEAT-003) are not part of this commit.

## Status

Story package, 45 photos with credits, voice, music, sfx and mix are done. Large media (wavs, images, mp4) are gitignored and rebuilt by the scripts.
