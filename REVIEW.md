# REVIEW: render and QA (v3, cool grade)

Deliverables (git-ignored): `renders/remy-reel-v3.mp4`, `renders/thumbnail.jpg`. v2 is untouched at `/projects/sandbox/remy-reel-v2`.

## Why v3
The v2 film was graded gold/brass/amber (mean R-B +9.7, 41% of saturated pixels in the yellow/orange band, worst frame 98%). The viewer disliked the golden palette. v3 removes every warm tint from the palette, the cards, the grade, the media and the thumbnail. Narration, music, shot list and timing are unchanged.

## Measured results

| Property | Value |
|---|---|
| Duration | 91.655 s (v2: 91.655 s) |
| Video | H.264, yuv420p, 1920x1080, 30 fps, crf 27 |
| Audio | AAC 256 kb/s, 48 kHz stereo, from the unchanged `master.wav` |
| Loudness (ebur128 on the mp4) | -14.1 LUFS integrated, peak -2.3 dBFS |
| Size | 18,120,205 bytes |
| md5 | `04918a466573fe437d528dfe47c2515e` |
| Thumbnail | `renders/thumbnail.jpg` 1280x720, graded banknote frame, "$1 BILLION." in azure, base frame passed through the gold/orange suppression so the "JULY 4" print on the banknote is grey; R-B -14.8, warm band 0%; viewed |
| `hyperframes lint` / `check` | 0 errors, 1 known warning (duplicate img discovery on b05a) / passes |
| `verify_media.py` | 21 videos, 30 photos, 0 problems |
| Caption contrast (`caption_contrast.py`) | worst caption 5.12:1, worst mid-frame text 4.40:1 (deliberate large-text exception, WCAG 3:1 for text of 60 px and up; these are the big stat and title words, not captions), PASS |
| `contrast_check.py` | PASS, now also covers card text: tag `#4A43C8` on parchment 5.8:1 (was `#8C86FF`, 2.45:1) |

Rendered with `scripts/render_segments.sh 0 3` (default quality), joined with `ffmpeg -f concat -c copy`, then `scripts/finalize.sh`.

## Palette
Ink `#0C1016`, paper `#F4F6F8`, accent azure `#5CB6FF` (`scripts/palette.py`). Cool ink and near-white paper keep the premium dark look of the references; azure gives the one accent colour (highlighted words, "$1 BILLION", chart bar, rules) with high contrast on ink and no warm component. See `analysis/STYLE_ANALYSIS_V3_PALETTE.md`.

## Colour balance, rendered frames (1 frame per second, 92 frames)
Source: `analysis/color_balance_render.txt` (`scripts/color_balance.py` statistics on pooled pixels).

| | mean R-B | mean hue | warm-band share (hue 20..70, sat > 0.25) | worst frame band share |
|---|---|---|---|---|
| v2 before | +9.7 | 34 deg (orange) | 40.87% | 97.6% |
| v3 after | -10.9 | 210 deg (blue) | 0.39% | 5.7% |

Swapped-in assets (`analysis/color_balance_swaps.txt`): P25 R-B -8.5, band 0.6%; P07 R-B -9.4, band 0.1%.

## Warm-tint fixes found by looking at frames
After the first v3 render the media grade still left gold in some footage (night skyline lights, sunlit towers, olive banknote clip, orange sunset skyline, mean band 2.1%, worst frame 19%). Added `scripts/suppress_warm.py`: hue-selective desaturation of hue 30..75 deg (gold, yellow, olive) on all 51 graded assets (30 photos, 21 clips), skin tones left alone; the sunset skyline P20 also loses its orange and pink. Re-rendered, then viewed contact sheets (one frame every 1 s, 3 sheets), the P20 and banknote frames at full size, and the thumbnail. The thumbnail base frame gets the same suppression with the low edge widened (no skin in that frame), so the "JULY 4" print is grey.

## What changed from v2
- Palette, card CSS, chart bar, highlight, thumbnail: cool (azure/ink/paper).
- Media: per-asset cast neutralised, shared cool filmic grade, gold suppression (above).
- Bar chart card now draws from frame 0 (was near-empty for about 1 s); dots card animates.
- Two mismatched media swapped: the Foursquare-era shot now uses P25, the 2012 headline background uses P07 (V06 and P11 no longer on those beats).
- `scripts/verify_media.py`: P18, P19, P30 (Public Domain) fail the "license URL linked" check because their Commons pages show the status in the Licensing/Permission section without linking the Public Domain Mark URL. The verifier now also accepts, only for items whose manifest license is Public Domain, a page whose Licensing/Permission section reads "Public domain". Each page was read to confirm (LoC and State Department works).

## Known gaps
- No human has listened to the film; taste of music and voice is unjudged.
- 17 of 21 video clips are upscaled from 720p and look softer than the 1080p ones.
- No free-license footage of the 2012 announcement exists; stand-in b-roll and later photos are labelled illustrative in `CREDITS.md` and `script/DESCRIPTION.md`.
- "13 employees" rests on secondary sourcing; the closing date is ambiguous (August vs 6 September 2012), so the film says "when the deal closed".
- Banknote and money clips are green-grey (dollar bills are green); they are not warm but are the most saturated non-blue footage.
- Skin tones were kept as is, so hands and faces retain a natural, slightly warm-neutral hue; they are outside the suppressed band by design.
- Speed ramps not implemented. 16:9 only.
- `grade_media.sh` now calls `suppress_warm.py --force` on each asset right after grading it, so the grade reproduces from one script (about 40 min). Editing the script regrades every asset on the next run.
- Asset-level warm band (`analysis/color_balance_assets.txt`): max 33.0% for P15 (R-B -3.3, a neutral grey-green foliage/bank photo, no gold visible), then P02 20.9% and P22 19.1% (both blue-grey, R-B -8.8 and -9.1). Mean 5.5%. The band counts any saturated pixel of hue 20..70 deg, so low-saturation olive and skin count; the rendered film measures 0.4%.
- The alert violet `#8C86FF` is now used only for the twist typecard glow on ink; text on parchment cards uses `#4A43C8`.
- Still-valid v2 items: stat counter shows a mid-count value like "$0M" briefly while counting; CC BY-SA items credited with links.
