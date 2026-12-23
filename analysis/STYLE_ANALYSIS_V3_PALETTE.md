# Style analysis v3: cool palette and grade

The v2 reel used a brass/gold accent on warm ink and a warm grade. The brief for v3 is to drop that look completely.

## Re-study of the 11 references (`_ref/an2/stats.json`)

Warm index = mean R minus mean B over sampled frames. Dominant swatches are the top quantised colours.

| ref | warm | mean sat | top swatches |
|---|---|---|---|
| DdR32Wpy4mg | +4 | 0.20 | #101010 #303030 #f0f0f0 |
| DeppenJMfjv | -5 | 0.16 | #101010 #f0f0f0 #303030 |
| Det5j7eum6i | +8 | 0.28 | #f0f0f0 #101010 #303030 |
| Df94xUysQpS | -34 | 0.21 | #f0f0f0 #3070f0 #303030 |
| DfjvaKBRf1z | +8 | 0.26 | #101010 #f0f0f0 #f0f0d0 |
| DgU51NNIBcL | +6 | 0.32 | #101010 #f0f0f0 #303030 |
| DgjQ0LCogNR | -5 | 0.18 | #f0f0d0 #101010 #f0f0f0 |
| Dgks-ZTIi4_ | +15 | 0.33 | #101010 #303030 #f0f0f0 |
| Dgm3V8hxY3I | +5 | 0.26 | #101010 #303030 #f0f0f0 |
| DgpS8RdAczS | -3 | 0.14 | #101010 #f0f0f0 #101030 |
| DhDtnooTyWW | +11 | 0.24 | #f0f0f0 #101010 #303030 |

Findings: nine of eleven sit between -5 and +11, so the references are neutral to slightly warm from skin and footage, not graded gold. Every palette is led by near-black, grey and white. Captions are white (or near-white) geometric sans; at most one accent shows up, and where it does (Df94xUysQpS) it is a clean blue (#3070f0 swatch). None uses brass or gold as a brand color. The old v2 grade recipe (`rs=+0.03 bs=-0.04 rh=+0.04 bh=-0.03`) pushed warm on purpose, which is what the references do not do.

## Palette (`scripts/palette.py`)

| token | hex | use |
|---|---|---|
| INK | #0C1016 | shadows, cards, scrim, background |
| PAPER | #F4F6F8 | caption text, flashes |
| ACCENT | #5CB6FF | the single accent: keyword, rules, highlight bar, bars for the deal |
| STONE | #A9B3BF | secondary text |
| ALERT | #8C86FF | twist beat only, cool violet-blue (no red or orange) |
| PARCHMENT | #E3E8EE | document cards (cool light grey) |

Hex values stayed as planned. Renames: BRASS to ACCENT, OXIDE to ALERT, the shot theme `oxide` to `alert`. The old `.leak` gradient (brass to oxide) is now accent to paper. All `rgba(20,17,15,...)` literals now come from INK through tokens, and `scripts/contrast_check.py` imports the palette.

## Grade (`scripts/grade_media.sh`, `scripts/grade_gains.py`)

1. Per-asset cast removal. `grade_gains.py` samples about 6 frames per video (the image for photos), then iterates per-channel gains against the clipped result until the mean sits at the target (R about 2 levels under the gray mean, B about 2 over, G 4.4 under). Dark assets get a more neutral target because the blue lifted blacks cool them further. The 4.4 green offset is measured: the grade adds that much green relative to R and B, which tinted every photo. Strength 0.9, gains clamped 0.5..2.0 (the plan said 75% and 0.8..1.25, but with those limits strongly warm sources such as P15 stayed at R-B +24 and +8 after grading). Gains are stored in `script/grade_gains.json`.
2. Shared cool filmic grade: `curves` lifting blacks to about 5.5/6/6.8% (slightly blue) and capping highlights at 93%, `eq saturation=0.85 contrast=1.04`, `colorbalance rs=-0.03 bs=0.03 rm=-0.01 bm=0.02`, neutral highlights.

## Results

`analysis/color_balance_assets.txt` (51 assets: 21 clips, 30 photos, measured by `scripts/color_balance.py`):

| set | mean R-B | min | max | mean share in 20..70 deg hue band |
|---|---|---|---|---|
| v2 graded (before) | +14.1 | -17.4 | +71.0 | 29.0% |
| raw sources | +6.5 | -37.3 | +85.0 | 16.6% |
| v3 graded (after) | -7.5 | -10.3 | -3.3 | 5.5% |

Every graded asset is inside the -12..+2 target. No asset has more than 3.6 levels of green above or below the R/B average. The remaining highest band share is P15 (33%, a photo of wood and skin tones, now neutral overall).

## Caption contrast

`scripts/caption_contrast.py` (graded frames under the 80% INK scrim): 0 failures, worst caption sample 5.12:1 (target 4.5:1), worst mid-frame large text 4.40:1 (target 3:1). Paper text is above 9:1 everywhere. The azure accent keyword is the tightest case: 4.75:1 against pure white behind the scrim in `scripts/contrast_check.py`, so the scrim alpha stays at 0.80. Outputs: `analysis/caption_contrast_shots.txt`, `analysis/contrast_check.txt`.
