# V4 MEASURE COMPARE: new film against the references and the section 8 targets

Generated from `scripts/measure_new.py` (real detectors run on the rendered mp4, same algorithm as `ref_deepstudy.py stage_cuts` and `ref_capchange.py`, results in `analysis/new_measure_v4.json`), `scripts/v4_metrics.py` (numbers designed in `script/shots.json`) and the reference measurements in `analysis/ref_measure_v4.json` and `STYLE_ANALYSIS_V4.md` section 4. Side-by-side images from `scripts/compare_refs.py` (`renders/qa/compare/`, git-ignored) were viewed: narration caption (Deppen, Df94), hero keyword (Dgm3), display stack (DgU51), line card (DgpS), glow counter (Deppen), typewriter (DdR32), lower third (Det5), annotation (DgpS), oblique numerals (DhDtn), end plate (Dgks), whip strip (Deppen) and cut cadence strips (Deppen, DdR32, Dgm3, Dgks).

## Cut rhythm (detector on the rendered mp4)

| Item | Reference (11 files) | Target | New, detector on mp4 | New, designed in shots.json | Status |
|---|---|---|---|---|---|
| Cuts per minute | median 58.5, pooled 65.0 (19 to 129) | 55 to 65 | 63.5 | 63.5 | in range |
| ASL | median 1.0 s | 0.9 to 1.2 s | 0.94 s | 0.92 s | in range |
| Median shot | median 0.58 s | 0.5 to 0.7 s | 0.60 s | 0.68 s | in range |
| Holds >= 3 s | thesis lines | 90 to 240 frames | 7 intervals (headline doc, `stock` hero, split card, end plate and others) | 4 shots | partly met, see below |
| Cuts within +-3 frames of a word onset | 54 to 85% | 60 to 80% | 66% | 67% | in range after loosening (was 95% / 98%). Still an implementation check against the `words.json` the film was built from, not a reference match |
| Cuts inside narration | 84% | >= 80% | 97% (designed) | 97% | implementation check only (same data the cuts were placed from) |

First render pass: the detector found 73 cuts (47.8 per minute, ASL 1.24 s, median 1.15 s) while shots.json designed 99. 33 designed cuts were between two crops of the same clip or photo and were invisible. Fix: `shots.py` now switches later pieces of a shot to another asset of the same subject pool (`POOLS`, for example Facebook campus photos, texting clips, money clips), and the rhythm table was made bimodal (0.5 s runs with 1.5 to 2.8 s holds). Detector result after the fix: 95 cuts, 62 per minute, then 64.1 with the final render.

## Caption (detector on the rendered mp4, full-resolution ROI y 920 to 1040)

| Item | Reference | Target | New | Status |
|---|---|---|---|---|
| Text height (bbox, with ascenders and descenders) | Deppen 42 px, Df94 about 37 px | 46 px font | 40 px median | match (font 46 px, bbox of lowercase lines) |
| Centre y | Deppen 90 to 91.5%, Df94 93.5% | 91% | 91.1% | match |
| Bottom margin | 35 to 65 px | >= 50 px | 71 px median | match |
| Words per card | 1.7 to 3.9 | mean 1.7 to 2.2, range 1 to 3 | 2.07, range 1 to 3 | in range |
| Swaps per second | 0.63 to 1.71 | about 1 | 0.91 detected (1.31 designed, caption is hidden under composed cards) | in range |
| Entry and exit | 0 frames | 0 frames | 0 frames (opacity set on the frame, no tween) | match |
| Offset to Whisper word onset | Deppen -50 ms, DdR32 +80 ms, Df94 +30 ms | within +-3 frames (100 ms) | +3 ms median (detector), -30 ms designed | implementation check only (captions were set from the same word times; the references carry about +-50 ms Whisper error, the Kokoro times are exact) |
| Frames with a caption | continuous narration | - | 79% | speech pauses and composed cards |

## Text devices (viewed side by side)

| Device | Reference | New | Result |
|---|---|---|---|
| Hero keyword | Dgm3 22.3: 62 px lead, 165 px keyword, left x 190 | 62 px lead + 165 px keyword, x 190; Oswald defocus variant `days before / THE DEAL` | close in layout and hierarchy (self-assessed by eye) |
| Display stack | DgU51 24.2: 75 px + 150 px | lead 62 px + `$500,000` 165 px | close (self-assessed by eye, no numeric check beyond geometry) |
| Line card | DgpS 21.3: whole line in one frame, Inter 600 | same, x 170, one frame; azure highlight on the key words | close (self-assessed by eye, no numeric check beyond geometry) |
| Typewriter | DdR32 14.0: mono 40 px, caret | JetBrains Mono on paper card, caret, corner handles | close (self-assessed by eye, no numeric check beyond geometry) |
| Counter | Deppen 1.5 to 3.6: glow, append per 10 frames | glow digits counting up | close (self-assessed by eye, no numeric check beyond geometry) |
| Lower third | Det5 24.0: 60 px name, 40 px second line | same geometry, x 104 y 810 | close after fix 2 (self-assessed by eye) |
| Annotation | DgpS 40.6 highlight, Det5 corner handles | circle draw on headline, corner handles on typed card | close (self-assessed by eye, no numeric check beyond geometry) |
| Whip | Deppen 3.43 to 3.67: 4+ frames of strong blur | 4 + 4 frames scale 1.2 and blur 28 px | partial, see gaps |

## Differences found by looking and what changed

1. The caption was shown under the hero keyword, line card, typed quote and headline cards (for example `days before` twice on one frame). In the references the composed card replaces the caption (Dgm3, DgpS). Fix in `comp_lib.py`: captions are skipped while those cards are on screen.
2. The bottom gradient (peak 0.86 from 70% of the height) greyed out the lower third (measured max luma 185 of 255), source lines and paper cards. Gradient now runs 80% to 88% at peak 0.8, is switched off under composed cards, and `caption_contrast.py` was updated to the new profile (worst 5.18:1).
3. Cuts between crops of one clip were not visible (see above).
4. Caption cards of 3 short words and 8 to 9 word phrases pushed words per card to 2.27; chunk sizes changed, now 2.07.
5. Whip easing power3 gave about 2 frames of visible blur; changed to power1 so the blur lasts about 3 to 4 frames.

## Cut interval distribution (detector on the rendered mp4, same detector on the references)

| Film | Intervals | p10 | median | p90 | Share <= 0.4 s | Share >= 1.5 s | Longest run of intervals <= 0.4 s | Runs of 5 or more | CV |
|---|---|---|---|---|---|---|---|---|---|
| v4 before review round 2 | 97 | 0.30 s | 0.70 s | 1.63 s | 11% | 13% | 4 | 0 | 0.72 |
| v4 now | 98 | 0.10 s | 0.60 s | 2.30 s | 44% | 20% | 14 | 3 (designed bursts); a second detector (ffmpeg scene, 0.12 and 0.2) also finds a fourth run near 69 s | 1.03 |
| Reference range (11) | 25 to 162 | 0.05 to 0.27 s | 0.10 to 0.70 s | 1.04 to 7.04 s | 33 to 83% | 6 to 45% | 2 to 36 | 0 to 9 | 0.86 to 2.37 |

(The earlier table counted runs at <= 0.5 s; this one counts <= 0.4 s, the burst definition.) Changes: three photo bursts of 9, 13 and 10 cuts every 4 to 8 frames, thesis holds across two lines, and J/L cuts 5 to 12 frames off the word. Designed values (`scripts/rhythm_plan.py`): CV 0.92, 33% <= 0.4 s, 3 runs of 5 or more, 71% near an onset. The detector reads a few more short intervals than designed because dissolves and whips can add a detected change. The film now sits inside the reference range on every row of this table.

## Remaining gaps

- Holds: the 90 to 240 frame target is met only up to 3.6 s (headline doc, `stock` hero, split card, end plate); other thesis lines are limited by the narration length.
- Burst shots: 9, 13 and 10 pieces in a row, every piece a different photo; Dgm3 and Dgks reach 20 or more. Longer runs would need a longer list line in the narration, which is unchanged.
- Out-whip on the shot before a whip is missing on some photo shots, so only the incoming 3 to 4 blurred frames show (strip 10).
- Reference whips also rotate and smear radially, which CSS blur plus scale does not reproduce.
- Cut counts of the references are over-counted by the detector on effects and fast motion; the new film is measured with the same detector so the comparison is like for like, but both numbers should be read as ratios.


## Review round 4 re-measure (render md5 `206377f1…`)
Detector on `renders/raw.mp4`: 99 cuts, 64.8 per minute, ASL 0.92 s, median 0.63 s, 5 holds of 3 s or more, 67% of cuts within 3 frames of an onset. Captions: 45 changes, 33% of frames carry a caption (composed numeral, date, split and counter cards now suppress the caption for their whole life). The "until then" photo and the facebook-acquisition burst are now one 3 s burst of 17 distinct pieces (pool of 17 images), so the 41 s run has no single-image hold.
