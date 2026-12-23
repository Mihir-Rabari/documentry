# Remy Reel v4: "13 People, 1 Billion Dollars" (Remy @RemyBriefs)

Documentary-style explainer: 1920x1080, 30 fps, 91.66 s, 98 shots (`script/shots.json`, median 0.60 s, 63.5 cuts per minute measured on the render, three photo bursts of distinct images). v4 rebuilds text and editing from `analysis/STYLE_ANALYSIS_V4.md` (hard-swap lowercase captions, hero keyword, line card, typewriter, counter, lower third, planned transitions); `analysis/V4_MEASURE_COMPARE.md` compares the render with the references. About 90% of shots use licensed real media (21 stock and Wikimedia video clips, 30 photos, all recorded in `CREDITS.md`), one palette (`scripts/palette.py`), 46 px lowercase hard-swap captions, Kokoro narration, original music and SFX, mixed to -14 LUFS.

**Topic assumption (swappable):** Instagram sold to Facebook for about $1 billion with 13 employees (announced 9 April 2012). To change it, replace `script/SCRIPT.md`, `script/FACTS.md` and the media picks, then rebuild.

**Output:** `renders/remy-reel-v4.mp4` and `renders/thumbnail.jpg` (both git-ignored). Verification results and known gaps are in `REVIEW.md`.

## Files
- `script/SCRIPT.md` narration with shot markers, `script/FACTS.md` fact table, `script/shots.json`, `STORYBOARD.md`, `captions.srt` (generated), `script/media_manifest.json` (source, author, license of every asset), `script/DESCRIPTION.md` (video description with credits).
- `scripts/recipes.py` shot recipes, `scripts/comp_lib.py` motion kit and captions, `scripts/build_comp.py`, `scripts/palette.py`.
- `scripts/fetch_media.py`, `grade_media.sh` (media, calls `suppress_warm.py`), `make_vo.py`, `make_music.py`, `make_sfx.py`, `mix.py` (audio), `verify_media.py` (license check).

## Rebuild
Paths come from the environment: `AIDOC_REF` (default `../_ref`, holds `bin/` with ffmpeg, `venv/`, `models/`, `hf/`), optional `AIDOC_PY`.
```
export AIDOC_REF=$(cd ../_ref && pwd); export PATH=$AIDOC_REF/bin:$PATH HF_HOME=$AIDOC_REF/hf MPLCONFIGDIR=$AIDOC_REF/mpl
python3 scripts/fetch_media.py && bash scripts/grade_media.sh      # only if assets/media is missing (grades, then gold-suppresses each asset; about 40 min)
$AIDOC_REF/venv/bin/python scripts/build_assets.py                 # voice, shots, music, sfx, mix (about 2 min)
python3 scripts/build_comp.py
npx -y hyperframes@0.9.100 lint && npx -y hyperframes@0.9.100 check
$AIDOC_REF/venv/bin/python scripts/motion_metric.py --to 91
bash scripts/render_segments.sh 0 3                                 # four segments, about 1 to 1.5 min each
for f in renders/seg/seg-0*.mp4; do echo "file '$PWD/$f'"; done > renders/seg/list.txt
ffmpeg -y -f concat -safe 0 -i renders/seg/list.txt -c copy renders/raw.mp4
bash scripts/finalize.sh                                            # mux master.wav, writes renders/remy-reel-v4.mp4
bash scripts/make_thumbnail.sh                                      # renders/thumbnail.jpg
python3 scripts/verify_media.py                                     # re-checks every license page (needs network)
python3 scripts/verify_sources.py                                   # source phrases; set SEC_CONTACT="Name email" to include sec.gov
$AIDOC_REF/venv/bin/python scripts/measure_new.py renders/raw.mp4   # real cut and caption detectors on the render
$AIDOC_REF/venv/bin/python scripts/compare_refs.py renders/raw.mp4  # side-by-side QA images in renders/qa/compare/ (git-ignored)
```
Use `scripts/render_segments.sh` in segments of 30 s or less; a single long render can exceed a tool timeout. mp4, wav and downloaded media are git-ignored.

## Licensing notes
Twelve assets are CC BY-SA. The film is treated as a collection that credits each item with its license link (see `CREDITS.md`, `script/DESCRIPTION.md`). Stock b-roll and later-dated photos are stand-ins and are labeled illustrative in the description.
`scripts/caption_contrast.py` checks both the caption strip and mid-frame graphic text.
