# Twenty Minutes: Inside the $6.3 Billion Binance Hack (Remy @RemyBriefs, film 3)

Fern-style calm documentary about the 29 October 2026 Binance hack, built with HyperFrames. Pipeline copied from `../ai-documentary-2` with a new look (see `script/STYLE.md`).

**Deliverable:** `renders/remy-binance-heist.mp4` (438.13 s, 1920x1080, 30 fps, H.264 + AAC, -15.0 LUFS, md5 in `REVIEW.md`). The mp4 is git-ignored; rebuild it with the commands below.

**Status:** done. Audio, visuals, render, fact re-check and YouTube package are complete. See `REVIEW.md` for gates, the fact-check table, defects fixed and known gaps (the audio has been checked by ASR and loudness tools only, not by a human listener).

## Upload package

| File | Use |
|---|---|
| `renders/remy-binance-heist.mp4` | the video |
| `assets/thumbnail.jpg` | thumbnail, 1280x720 |
| `script/YOUTUBE.md` | title, description (chapters, sources, credits, disclosures), tags |
| `script/CHAPTERS.txt` | chapters, also inside the description |
| `script/captions.srt` | English subtitles |
| `script/CREDITS.md` | asset credits and licences |

## Rebuild

```
export PATH=/projects/sandbox/_ref/bin:$PATH HF_HOME=/projects/sandbox/_ref/hf MPLCONFIGDIR=/projects/sandbox/_ref/mpl
/projects/sandbox/_ref/venv/bin/python scripts/build_assets.py   # voice, shots, music, sfx, mix (make_music.py alone takes over 15 min)
python3 scripts/build_comp.py                                    # index.html + compositions/
(cd scripts && python3 make_srt.py && python3 make_chapters.py)  # script/captions.srt, script/CHAPTERS.txt
npx -y hyperframes@0.9.100 lint && npx -y hyperframes@0.9.100 check
npx -y hyperframes@0.9.100 render --crf 22 --workers 4 -o renders/raw.mp4   # about 11 min, one call, about 900 MB because of the grain
scripts/finalize.sh renders/raw.mp4 && rm renders/raw.mp4              # crf 27 + limited AAC -> renders/remy-binance-heist.mp4
/projects/sandbox/_ref/venv/bin/python scripts/motion_metric.py --thr 0.3 --video renders/remy-binance-heist.mp4
scripts/make_thumbnail.sh                                        # assets/thumbnail.jpg from thumbnail/index.html
python3 scripts/verify_sources.py                                # re-open every source URL and check key phrases
```

If one call cannot hold an 11 minute render, use `scripts/render_segments.sh` (30 s segments, resumable) and concat before `finalize.sh`.

`spike/` holds the Three.js globe test and its contact sheet. No third-party images are used.
