# Remy Reel: "13 People, 1 Billion Dollars" (Remy @RemyBriefs)

Fast-cut explainer reel in the style measured from the 11 reference posts (`analysis/STYLE_ANALYSIS.md`): 1920x1080, 30 fps, 91.7 s, 63 shots (median about 1.3 s), always-on lowercase word captions with highlighted key words, stat and headline cards, brand end plate, -14 LUFS.

**Topic assumption (swappable):** Instagram sold to Facebook for about $1 billion with 13 employees (9 April 2012). To change it, replace `script/SCRIPT.md` and `script/FACTS.md`, then rebuild.

**Status:** script, facts, voice, music, sfx, mix, compositions and captions are done; lint, check and the motion metric pass. Rendered: `renders/remy-reel.mp4`, 91.7 s, 1920x1080, 30 fps, -14.1 LUFS, md5 `534ac09190179732d81d83849470ebd1`. Checked by ffprobe, loudness, a motion metric, 30 viewed frames and a speech-to-text pass on the final audio; no human has listened to it. See `REVIEW.md` for the gaps.

## Files
- `script/SCRIPT.md` narration with `[S recipe|k:v]` shot markers and `*key words*`; `script/FACTS.md` fact table with sources; `script/CREDITS.md`; `script/STORYBOARD.md`, `script/shots.json`, `script/captions.srt` (generated).
- `scripts/recipes.py` shot recipes (slam, stat, date, phone, collage, swap, dots, bars, headline, postcard, split, endplate), `scripts/comp_lib.py` motion kit and captions, `scripts/build_comp.py`.
- `scripts/make_vo.py` (Kokoro), `make_music.py` (original 112 BPM bed), `make_sfx.py` (custom cues on every cut), `mix.py` (-14 LUFS).

## Rebuild
```
export AIDOC_REF=$(cd ../_ref && pwd); export PATH=$AIDOC_REF/bin:$PATH HF_HOME=$AIDOC_REF/hf MPLCONFIGDIR=$AIDOC_REF/mpl
$AIDOC_REF/venv/bin/python scripts/build_assets.py   # voice, shots, music, sfx, mix (about 2 min)
(cd scripts && python3 make_srt.py)
python3 scripts/build_comp.py
npx -y hyperframes@0.9.100 lint && npx -y hyperframes@0.9.100 check
$AIDOC_REF/venv/bin/python scripts/motion_metric.py --step 0.5 --to 91 --thr 1.0
SEC_CONTACT="Your Name you@yourdomain.tld" python3 scripts/verify_sources.py   # SEC needs a real contact
```
Paths default to the `_ref` directory next to this repo (`../_ref`, defined once in `scripts/common.py`); set `AIDOC_REF` (and optionally `AIDOC_PY`) to use another location. Render with `scripts/render_segments.sh` then `scripts/finalize.sh`. The mp4 and wav files are git-ignored.
