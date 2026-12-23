# REVIEW: render and QA (v2)

Deliverables (git-ignored): `renders/remy-reel-v2.mp4`, `renders/thumbnail.jpg`.

## Shot count
54 shots, equal to `len(script/shots.json["shots"])`. README states the same number. Median shot 1.6 s, longest 3.56 s.

## Measured results

| Property | Value |
|---|---|
| Duration | 91.655 s |
| Video | H.264, yuv420p, 1920x1080, 30 fps, crf 27 |
| Audio | AAC 256 kb/s, 48 kHz stereo |
| Loudness (ebur128 on the mp4) | -14.1 LUFS integrated, LRA 1.4 LU, peak -2.3 dBFS (master.wav: -14.0 LUFS) |
| Size | 18,453,359 bytes |
| md5 | `eff1a17cf04178525732db0193b15ef1` |
| Thumbnail | `renders/thumbnail.jpg` 1280x720, real banknote footage frame, title in the film palette; viewed |
| `hyperframes lint` | 0 errors, 1 warning (duplicate img discovery on b05a, harmless) |
| `hyperframes check` | passes |
| `verify_media.py` | 21 videos, 30 photos, 0 problems (license pages re-fetched) |
| Motion metric (0.5 s step) | lowest single step difference 0.54, median 6.84; no 2 s window below 1.0 |

Rendered with `scripts/render_segments.sh 0 3` (30, 30, 30 and 1.7 s), joined with `ffmpeg -f concat -c copy`, then `scripts/finalize.sh`.

## What I looked at
- Contact sheets of the final mp4, one frame every 2 s (46 frames), plus close-ups of the caption strip at 60 to 62 s and 68.6 to 71 s.
- Found and fixed one defect: at 61.4 s the aligner could not time "one hundred" (about 0.03 s long), so that card overlapped "ninety-four million in" and garbled for a moment. `scripts/comp_lib.py` now stretches untimed words over the following matched word; the whole film was re-rendered and the 60 to 64 s strip viewed again, now clean ("one hundred" then "ninety-four million in").
- blackdetect (d=0.1 s) reports 3 spans: 0.03 to 0.47 s (fade-in from ink), 28.13 to 28.50 s (the 13-dots card) and 31.07 to 32.13 s (the bar chart card while its bars draw in). These are dark ink-colored cards with graphics, not dropouts; the 1 s span shows only an axis and caption for its first half, which is weak.
- Speech-to-text (whisper.cpp small.en through `hyperframes transcribe`) on the final audio recovered the full narration (223 words), including the 521 million and 194 million lines. It misheard the names "Systrom" and "Remy". This checks intelligibility only.

## Known gaps
- No human has listened to the film (no audio device); taste of music balance and voice is unjudged.
- 17 of 21 video clips are upscaled from 720p sources and look softer than the 1080p ones.
- No footage or photo of the 2012 announcement exists under an allowed license; the film uses stand-in b-roll, portraits and graphic cards for it.
- "13 employees" rests on secondary sourcing (a Business Insider headline; body paywalled).
- The closing date is ambiguous (10-K says August 2012, Wikipedia says 6 September 2012), so the film says only "when the deal closed".
- Speed ramps were not implemented; clips play at constant speed.
- Motion metric: the lowest single step diff is 0.54 (below the 1.0 threshold), although no 2 s window falls below 1.0. Static spots are the dots card and the chart card at 28 to 33 s.
- The bar chart card at 31 to 32 s starts nearly empty.
- Several photos are Wikimedia CC BY or CC BY-SA; credits are in `CREDITS.md` and `script/DESCRIPTION.md`, to be pasted into the video description.
- 16:9 only; a vertical cut would need a layout pass.

## Review follow-up (2026-12-24 review)
No visuals or media changed, so the mp4 was not re-rendered: `renders/remy-reel-v2.mp4` is unchanged (91.655 s, same md5 as above).
- Fixed: CC BY-SA position is now declared in `CREDITS.md` and `script/DESCRIPTION.md` (film treated as a collection; the 12 BY-SA items V10, V21, P11, P12, P14, P15, P16, P20 to P24 keep their own license and are credited with links).
- Fixed: P18, P19, P30 now have `license_url` (Public Domain Mark); author was already present. `CREDITS.md` regenerated.
- Fixed: `scripts/caption_contrast.py` also tests mid-frame kicker, number and quote text over the dimmed media (3:1 large-text threshold). Worst case 3.90:1, 0 failures (`analysis/caption_contrast_shots.txt`).
- Fixed: `script/SCRIPT.md` target length changed from about 80 s to about 90 s (the film runs 91.7 s).
- Disclosed instead of replaced: the stand-in b-roll and the post-2012 photos (2019 campus aerial, 2018 portraits) are labeled as illustrative in the description and `CREDITS.md`. No free-license 2012 footage exists, and re-picking clips would need new licensing checks and a full re-render.
- Not fixed, stat counter: the "$0M" frame seen in the review is mid-count. The counter reaches its final value within 0.9 s (`scripts/recipes.py`, `sh.cnt`), and the settled number then holds for the rest of the shot (at least 0.6 s on the shortest stat shot).
- Not fixed, dead frames: the near-empty chart (about 1 s) and static dots card (28 to 33 s) remain as listed in Known gaps; fixing them means re-rendering segments for a cosmetic gain.

## Topic assumption
No topic was given. Instagram's sale to Facebook was assumed because it fits the reference genre. To swap, see README.
