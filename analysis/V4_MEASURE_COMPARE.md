# V4 MEASURE COMPARE: new film against the references and the section 8 targets

Generated from `scripts/measure_new.py` (real detectors run on the rendered mp4, same algorithm as `ref_deepstudy.py stage_cuts` and `ref_capchange.py`, results in `analysis/new_measure_v4.json`), `scripts/v4_metrics.py` (numbers designed in `script/shots.json`) and the reference measurements in `analysis/ref_measure_v4.json` and `STYLE_ANALYSIS_V4.md` section 4. Side-by-side images from `scripts/compare_refs.py` (`renders/qa/compare/`, git-ignored) were viewed: narration caption (Deppen, Df94), hero keyword (Dgm3), display stack (DgU51), line card (DgpS), glow counter (Deppen), typewriter (DdR32), lower third (Det5), annotation (DgpS), oblique numerals (DhDtn), end plate (Dgks), whip strip (Deppen) and cut cadence strips (Deppen, DdR32, Dgm3, Dgks).

## Cut rhythm (detector on the rendered mp4)

| Item | Reference (11 files) | Target | New, detector on mp4 | New, designed in shots.json | Status |
|---|---|---|---|---|---|
| Cuts per minute | median 58.5, pooled 65.0 (19 to 129) | 55 to 65 | 64.1 | 66.1 | in range (designed value 1.7% over) |
| ASL | median 1.0 s | 0.9 to 1.2 s | 0.93 s | 0.90 s | in range |
| Median shot | median 0.58 s | 0.5 to 0.7 s | 0.70 s | 0.70 s | in range (upper edge) |
| Holds >= 3 s | thesis lines | 90 to 240 frames | 2 (split card 3.6 s, end plate 3.6 s) | 2 | gap, see below |
| Cuts within +-3 frames of a word onset | 54 to 85% | >= 55% | 95% | 98% | implementation check only, not a reference match: the cuts were snapped to the same `words.json` times. 95% is above every reference (max 85%), so the film is locked more tightly than any reference |
| Cuts inside narration | 84% | >= 80% | 99% (designed) | 99% | implementation check only (same data the cuts were placed from) |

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

| Film | Intervals | p10 | median | p90 | Share <= 0.4 s | Share >= 1.5 s | Longest run of intervals <= 0.5 s | Runs of 5 or more |
|---|---|---|---|---|---|---|---|---|
| v4 | 97 | 0.30 s | 0.70 s | 1.63 s | 11% | 13% | 4 | 0 |
| Reference range (11) | 25 to 162 | 0.05 to 0.27 s | 0.10 to 0.70 s | 1.04 to 7.04 s | 33 to 83% | 6 to 45% | 2 to 36 | 0 to 9 |

Coefficient of variation of the interval: v4 0.72, references 0.86 to 2.37. The film is more regular than every reference and has no burst run of 5 or more. Aggregate cuts per minute, ASL and median are in range, but those rows only match in aggregate. The shape (bursts followed by long gaps) is not matched. DhDtn (longest run 2) and DgjQ (4) are the references closest to the film's shape.

## Remaining gaps

- Holds: only two shots of 3 s or more (the split `13 / 1B` thesis and the end plate). The other thesis lines are 1.2 to 2.3 s because the narration of those lines is that short. Longer holds would need the line to span more narration, or a hold across two thesis lines. The target of 90 to 240 frames is therefore not met by this script; the target is stated as unmet, not lowered.
- Burst shots: 3 to 4 at about 0.3 s; Dgm3 and Dgks have 10 to 20 in a row. The film has no long list sequence that would carry such a burst. Not fixed in this pass: a burst needs new shot timing, sfx and a full re-render and is tied to open question 4 in `REVIEW.md` (rhythm target). The distribution table above reports the gap instead of hiding it behind the median.
- Out-whip on the shot before a whip is missing on some photo shots, so only the incoming 3 to 4 blurred frames show (strip 10).
- Reference whips also rotate and smear radially, which CSS blur plus scale does not reproduce.
- Cut counts of the references are over-counted by the detector on effects and fast motion; the new film is measured with the same detector so the comparison is like for like, but both numbers should be read as ratios.
