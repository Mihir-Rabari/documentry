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
- `scripts/build_comp.py` (uses `comp_lib.py` motion kit, `recipes.py` 20 shot recipes, `comp_data.py` chart data) writes `index.html` and `compositions/b*.html` (scenes, at most 5 shots each) plus `compositions/caps*.html` (always-on captions, active word highlighted, from `words.json`).
- Every shot has a Ken Burns or parallax camera move, an ambient background (drifting blobs, grid, scan line, particles), per-character or per-word kinetic type, an entry shape transition, and a live timecode and shot counter, so no frame is static.
- Render: `bash scripts/render_segments.sh 0 13` (30 s segments into `renders/seg/`, about 75 s each, resumable), then join and mux:
  `ffmpeg -f concat -safe 0 -i renders/list.txt -i assets/audio/mix/master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest renders/the-hungry-machine.mp4`
- Checks: `npx -y hyperframes@0.9.100 lint`, `... check`, `python3 scripts/motion_metric.py` (needs numpy and Pillow, e.g. `/projects/sandbox/_ref/venv/bin/python`), `python3 scripts/review_snap.py 1 120` for contact sheets.
- Deliverables: `script/captions.srt`, `CHAPTERS.txt`, `assets/thumbnail.jpg`, `script/YOUTUBE.md`. See `REVIEW.md` for verification results and known gaps.

## Status

Complete. Large media (wavs, images, mp4, `.hyperframes/` caches) are gitignored and rebuilt by the scripts. Final video: `renders/the-hungry-machine.mp4` (415.08 s).
