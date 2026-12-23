# STYLE ANALYSIS V4: how the 11 references build text and edit

Method (all numbers reproducible with `scripts/ref_*.py`; raw numbers in `analysis/ref_measure_v4.json`):

- Full-resolution frames: 6 fps dense pass of every reference plus 20 fps windows (+-0.4 s) around up to 40 cuts per reference, and native-fps strips around caption changes (`ref_strip.py`). Frames live in `_ref/an4/<id>/{dense,cut}/` and `_ref/an4/strips/`; they are never committed. I opened about 40 individual full-resolution frames and strips with the image reader, and 11 contact sheets of 36 frames plus 11 narration-to-picture sheets (10 moments per reference).
- Whisper `small.en` word times (`hyperframes transcribe`, whisper.cpp) for all 11 references (`_ref/an4/<id>/words.json`). Every reference has speech, none is music-only. Word times are +-50 ms accurate and whisper.cpp spreads words evenly across pauses, so pause statistics are weak (see Limits).
- Cuts: per-frame luma difference at 320x180 with local-median thresholding (`ref_deepstudy.py cuts`). Transition class, camera moves (ORB features + similarity transform between the first and last frame of a shot, `ref_edit.py`), text blocks (`ref_textmask.py`, `ref_textstable.py`), caption-change timelines in a fixed ROI (`ref_capchange.py`), audio onsets (spectral flux, `ref_measure.py`).
- Reference id key, with what each one is (so claims below are readable): **DeppenJMfjv** B&W "0.01% of humanity ... builders" montage (27.9 s). **DdR32Wpy4mg** 2.39:1 letterboxed B&W portraits and typewriter (51.8 s). **Det5j7eum6i** "Andrew Garfield casting" film-parody explainer (69.0 s). **Df94xUysQpS** presenter plus isometric 3D AI-model explainer (129.8 s). **DfjvaKBRf1z** "We" essay, Facebook, iMac, Bezos, Gates (74.3 s). **DgjQ0LCogNR** After Effects UI/typing demo (31.9 s). **Dgks-ZTIi4_** "COOLER CAMPAIGNS", phone, CRT "THEN, IT JUST" (75.8 s). **Dgm3V8hxY3I** podcast with mixed-size captions, "1.6 billion" (40.4 s, **59.94 fps, not 29.97**). **DgpS8RdAczS** "500x smaller" kinetic type (57.5 s). **DgU51NNIBcL** "Palmer LUCKY" documentary (71.7 s). **DhDtnooTyWW** "Since 2023 / Every Year I Wait" (36.9 s).
- Pixel sizes are quoted at the reference's own frame size (about 1920x1080, so px is roughly 1920x1080 px). `%H` = percent of frame height.

---

## 0. Headline findings (what v3 got wrong)

1. **Captions in the references are hard swaps, not animated.** Measured entry on caption changes: median 1 to 4 active frames inside the text box (`ref_measure.py` event_summary.median_active_frames: Dgm3 1, DgpS 1, Det5 2.5, DhDtn 2, DfjvaK 3, DdR32/Deppen/Df94/DgU51 4, DgjQ 7 incl. typing). Strips show zero-frame swaps: Deppen "know as" at t=9.43 becomes "the builders" at t=9.47 on the next frame, same frame as the picture cut (`strips/DeppenJMfjv_9.40.png`). Dgm3 appends words with no fade at 20 Hz sampling (`strips/Dgm3V8hxY3I_21.85.png`). DgpS replaces a whole line in one frame (`strips/DgpS8RdAczS_21.30.png`, t=21.30 to 21.33). The only true fades are DhDtn "Every" grey to black over 7 frames at 30 fps (t=14.97 to 15.20) and glow-bearing title text in Det5. v3 animates every caption in with a pop; the references do not.
2. **Text is a set of different systems inside one video**, chosen per beat (counted by eye from sheets and frames: Det5 6, Dgks 5, DgpS 6, Dgm3 4). v3 uses one caption style for the entire reel.
3. **Text is composed around the footage**, not on a fixed bottom band, in 8 of 11 references: it sits beside or above the speaker's face (Dgm3 22.3 s: "we get like" at x 450 to 815, y 290 to 350, "1." at x 190, never over the face), left third next to a profile (DgU51 24.2 s "Palmer LUCKY" at x 185 to 825), or in the exact centre (Dgks 31.3 s, Det5 20.5 s). Only Deppen (y 91.5%) and Df94 (y 93.5%) use a bottom band, and both use a small size (3.4 to 3.9 %H).
4. **Text persists across picture cuts** and changes on its own clock. Det5 20.43 to 20.47: "The Social" stays pixel-identical while the picture changes underneath (`strips/Det5j7eum6i_20.30.png`). Captions follow words (median offset to the nearest word onset: Deppen -50 ms, Det5 -2, DfjvaK -17, Dgks 0, Dgm3 +7, Df94 +30, DgU51 +27, DgjQ +63, DgpS +74, DdR32 +80), i.e. within about 3 frames of onset, not tied to cuts. Only 28% of Deppen caption changes land within 1 frame of a cut (`ref_capchange.py`), 6.5% in Df94, 53% in DdR32.
5. **Cuts are rarely placed in pauses**: 606 of 722 detected cuts (84%) fall inside a spoken word, so narration runs continuously across picture cuts (the J/L-cut default). Cuts are only moderately word-locked: 38 to 85% within +-3 frames of a word onset against 29 to 61% expected by chance (table 4.2). The edit is built from the voice rhythm, not from pauses.
6. **Typical rhythm**: 722 cuts in 667 s of reference = 65 cuts/min, median per reference 58.5 cuts/min (range 19 to 129). v3's average shot was longer than the median reference and its text beats were slower.

---

## 1. TEXT

### 1.1 Typefaces (category, weight, case)

| Ref | System | Face (nearest free match) | Weight | Case | Evidence |
|---|---|---|---|---|---|
| DeppenJMfjv | narration caption | geometric sans, round "a" "g" (Poppins/Gilroy class; Poppins Medium) | 500 | all lowercase | `dense/d_0060.png` t=9.83 "the builders" |
| DeppenJMfjv | counter "0.01%" | same family, with white glow | 500 to 600 | digits | t=1.5 to 3.6, `sheet_00.jpg` |
| DdR32Wpy4mg | caption | high-contrast serif (Times class; Playfair Display Regular) | 400 | lowercase | `fr/DdR32Wpy4mg_12.3.png` "people" |
| DdR32Wpy4mg | typed line | monospace, typewriter ink navy on pale blue paper, 3 px caret | 400 | lowercase | `fr/DdR32Wpy4mg_14.0.png` t=14.0 |
| Det5j7eum6i | title and phrases | geometric sans (Poppins SemiBold) with soft white glow | 600 | Title Case | `fr/Det5j7eum6i_20.5.png` |
| Det5j7eum6i | lower third | same, second line in lilac | 600 | Title Case | sheet_03, t=22 to 25 |
| Det5j7eum6i | quote card | bold serif on white | 700 | sentence | broll t=27.8, 44.7 |
| Df94xUysQpS | caption | neo-grotesque (Google Sans class; Inter Medium) | 500 | sentence case | `fr/Df94xUysQpS_33.7.png` t=33.7 "has finally" in #2275FD |
| Df94xUysQpS | object labels | same, 2 lines (semibold + regular) | 600 / 400 | Title Case | same frame, "Frontier / models" |
| DfjvaKBRf1z | lower third / names | condensed bold sans | 700 | Title Case | sheet_04, t~46 "Bill Gates" |
| DfjvaKBRf1z | essay line | grotesque, mixed with typewriter-in-box UI | 400 to 500 | sentence | sheets 00 and 01 |
| DgjQ0LCogNR | big opener | grotesque Medium, tight tracking | 500 | sentence | sheet_02 t=0 "So here's exactly how" |
| DgjQ0LCogNR | typing field | UI sans in a field with caret | 400 | sentence | sheet_02, t=1 to 6 |
| Dgks-ZTIi4_ | hero word | extra-condensed grotesque, bold (Antonio/Bebas class; Oswald Bold) plus a small serif aside | 700 / 400 | ALL CAPS / Title | `fr/Dgks-ZTIi4__31.3.png` "COOLER Fable 5.2" |
| Dgks-ZTIi4_ | small caption | grotesque Regular | 400 | lowercase | t=30.85 to 31.13 "had", "the" |
| Dgks-ZTIi4_ | CRT terminal | monospace, orange cursor block | 500 | ALL CAPS | sheet_05, t=34 to 37 "THEN, IT JUST" |
| Dgm3V8hxY3I | caption | Helvetica Neue class (Inter Tight/Inter) | 400 | lowercase lead, keyword in digits/lowercase | `fr/Dgm3V8hxY3I_22.3.png` |
| DgpS8RdAczS | line captions | Helvetica Neue Medium/Bold, tracking about -0.04 em | 600 to 700 | lowercase or ALL CAPS ("IN 3 MONTHS") | `strips/DgpS8RdAczS_21.30.png` |
| DgpS8RdAczS | italic script accent | serif italic "scratch" | 400 | lowercase | broll t=30.9 |
| DgU51NNIBcL | titles | Helvetica Bold, tracking about -0.05 em, "Palmer" mixed case over "LUCKY" caps | 700 | mixed + caps | `fr/DgU51NNIBcL_24.2.png` |
| DgU51NNIBcL | caption | grotesque Regular, very small | 400 | lowercase | sheet_04 t=26 to 29 "at 19", "a camper trailer" |
| DhDtnooTyWW | words | Helvetica Black/Bold Oblique (slanted), black or white by background | 800 | Title Case + digits | `fr/DhDtnooTyWW_13.5.png`, strip t=14.8 |

Typeface count per video: Det5 3, Dgks 4, DgpS 3, Deppen 1, Df94 1, Dgm3 1, DgU51 2, DdR32 3. The sans families are all neo-grotesque or geometric, never rounded or display, weights 400 to 700 (800 only for DhDtn numerals). Case follows the system: captions lowercase (Deppen, DdR32, Dgks small, Dgm3, DgpS), titles Title Case, impact words ALL CAPS (Dgks "COOLER", DgU51 "LUCKY", DgpS "IN 3 MONTHS").

### 1.2 Size, position, margins (measured on full-resolution frames)

| Ref | Element | Size | Position (centre or anchor) | Margin | Source frame |
|---|---|---|---|---|---|
| Deppen | caption | glyph block 295 x 45 px for "the builders" (font about 46 px, 4.3 %H) | x centre 50%, y centre 91.5% | bottom 65 px (6.0%) | d_0060 (t=9.83) |
| Deppen | counter | digit height 85 px (7.9 %H) | centre, y 50 to 55% | n/a | strips t=3.2 |
| DdR32 | serif caption | ascender height 30 px (2.8 %H), 94 px wide for "people" | x 51.6%, y 52% (on the chest) | inside 2.39:1 picture | fr 12.3 |
| DdR32 | typed line | x-height 22 px, ascender 36 px (3.3 %H) | left x 510 px (26.6%), y 39% | none | fr 14.0 |
| DdR32 | letterbox | bars about 138 px top and bottom of 1078 (12.8% each, picture 2.39:1) | | | fr 12.3 / 14.0 |
| Det5 | title | cap height about 55 px (5.1 %H), font about 80 px | left anchor x 510 px (26.6%), y centre 58% | | fr 20.5 |
| Det5 | lower third | font about 60 px | x 104 px (5.4%), y 75 to 78% | left 104 px | sheet_03 t=22 |
| Df94 | caption | font about 37 px (3.4 %H), 205 px wide for 11 chars | x 50%, y 93.5% | bottom 35 px | fr 33.7 |
| Df94 | labels | "Frontier" 56 px semibold, "models" 52 px regular | beside object, x 8 to 19% | | fr 33.7 |
| DgU51 | "LUCKY" | cap height 150 px (13.9 %H), font about 210 px | left anchor x 185 px (9.7%), y 44 to 58% | left 185 px | fr 24.2 |
| DgU51 | "Palmer" | cap height 75 px | same x, y 33 to 43% | | fr 24.2 |
| DgU51 | caption | font about 24 px (2.2 %H) | y about 87% | | sheet_04 |
| Dgks | "COOLER" | cap height 115 px (10.7 %H) | left x 300 px (15.6%), y centre 49% | | fr 31.3 |
| Dgks | aside "Fable 5.2" | font about 45 px serif, baseline aligned right of the word | | | fr 31.3 |
| Dgks | small caption | font about 30 px | x 50%, y 49% | | strip t=30.85 |
| Dgm3 | lead line | font about 62 px (5.7 %H) | x 450 px (23%), y 270 to 350 (28 to 32%) | | fr 22.3 |
| Dgm3 | keyword | digit height 120 px (11 %H), font about 165 px | x 190 px (9.9%), y 40 to 50% | left 190 px | fr 22.3 |
| DgpS | line | font about 90 px (8.3 %H), 1090 px wide for "with equivalent context" | left x 170 px (8.8%), y centre 49% | left 170 px | strip t=21.3 |
| DhDtn | "2023" | cap height 265 px of 718 (37 %H) | right of inset | | fr 13.5 |
| DhDtn | "Since" | cap height 70 px of 718 (9.7 %H) | above the numerals | | fr 13.5 |

Automated, noisier text-block statistics for all references (stable blocks over at least 3 consecutive 6 fps frames) are in `_ref/an4/<id>/textstable.json`; they agree: small captions have height 17 to 20 px median (1.6 to 1.9 %H) with text-bearing rows at 85 to 95% for Deppen, DdR32, Df94 and 49 to 52% for Det5, DgjQ, Dgks, Dgm3, DgpS.

Safe margins: the lowest text bottom edge is 65 px from the bottom in Deppen and 35 px in Df94 (i.e. the bottom band is allowed to go beyond a 5% title-safe line), left anchors are 104 to 190 px (5.4 to 9.9%), nothing within 80 px of the top edge except Det5 lower thirds (top margin 108 px).

### 1.3 Colour, outline, shadow, background

- Colour: pure or near-pure white for text over footage. Measured `#FCFCFC` ("LUCKY", DgU51 24.2 s) and `#FFFFFF` (DgpS). Black on white cards (Det5 17.2 s, DhDtn). One saturated accent per scene, used on one word or one object label: Df94 `#2275FD` (measured on "has finally", t=33.7), Det5 lilac second line, DgjQ orange/yellow brackets and caret, Dgks orange cursor block.
- No stroke or outline in any reference. No box behind captions (Df94 and Deppen captions sit directly on footage). Shadow: none visible on Deppen "the builders" (d_0060), glow on Det5 title and Deppen counter (about 12 to 20 px soft white halo at 30 to 50% opacity), faint dark shadow only where text sits on bright footage (DgU51 "LUCKY" over sky, 24.2 s). Legibility comes from placement on the dark part of the shot plus footage grade, not from outlines.
- Backgrounds for text-only beats: near-black `#110E12` (DgpS t=21.3, measured) or white `#FFFFFF` (Df94, Det5 17.2 s, DhDtn).
- Text colour inversion across a boundary (DhDtn 13.5 s): the same numeral "2023" is white where it overlaps the dark inset and black over the white page (two clipped copies).

### 1.4 Words per card, word-by-word vs phrase vs line, timing against speech

Approximate words per card = Whisper words per second divided by caption changes per second (`ref_measure.py`): Deppen 1.7, DfjvaK 2.0, DgU51 2.0, Dgm3 2.1, DgpS 2.3, Det5 2.8, DgjQ 2.9, Dgks 2.9, DdR32 3.2, DhDtn 3.5, Df94 3.9. Observed delivery mode:

- **Phrase chunks of 1 to 3 words, hard swap** (Deppen, Dgks small captions, DgU51 small captions, DdR32 serif). Deppen sequence from `sheet_00/01`: "That is / the / fraction / of / humanity / who / will / actually / change / the / world / more commonly / know as / the builders / because inside / a builder's brain". Mean 1.4 words, range 1 to 3. Chunk boundary = syntax boundary, not a fixed count.
- **Cumulative append** (Dgm3 18 to 24 s, Det5 20.3 s): "we" then "we get" then "we get like" with the earlier words staying put (left-anchored) while the keyword is typeset larger on a second line; "1." then "1.6 billion". Det5 "The Social" to "The Social Network" at t=20.60 (`strips/Det5j7eum6i_20.30.png`).
- **Full line at once** (DgpS 21.33 s "with equivalent context"; Df94 3 to 5 word subtitle lines).
- **Typewriter** (DdR32 t=13.2 to 14.4 for "that were no smarter than you", 30 characters in about 1.2 s = 25 chars/s, one character per frame at 25 fps; DgjQ 1 to 6 s "But before we jump into After Effects" at about 14 chars/s inside a UI field; Dgks 34 to 37 s terminal, caret block).
- Timing: caption change minus nearest word onset, median, ms: Deppen -50 (n=39), Det5 -2 (n=14), DfjvaK -17, Dgks 0, Dgm3 +7, Df94 +30 (n=124), DgU51 +27, DgjQ +63, DgpS +74, DdR32 +80 (n=55). All inside +-3 frames at 25 to 30 fps, so captions are set to the word onset, at most 1 to 2 frames early.
- Hold: a caption stays until the next word group starts (no gap), except cards for emphasis. Deppen text is present on 57% of frames in the caption ROI, Df94 82%, DdR32 68%.

### 1.5 Entry and exit animation (frames at the reference's native fps)

| Device | Entry | Exit | Evidence |
|---|---|---|---|
| Hard swap caption | 0 frames (appears at full opacity on one frame) | 0 frames (next card replaces it) | Deppen 9.43 to 9.47; DgpS 21.30 to 21.33; Dgm3 21.85 to 22.5 |
| Cumulative append | 0 frames per word | holds, whole block swaps at the next phrase | Dgm3, Det5 |
| Glow title | 0 frames, soft halo constant | hard | Det5 20.3 to 20.8 |
| Fade grey to black | 7 frames at 30 fps (t=14.97 to 15.20) with a scale 1.6 to 1.0 move over 10 frames | cut | DhDtn strip t=14.80 |
| Pull-focus under hero word | background blur resolves over about 12 frames at 25 fps while "COOLER" is static | hard cut | Dgks 31.17 to 31.45 |
| Typing | 1 char per 1 to 2 frames, caret 3 px, no fade | line removed on cut | DdR32 14.0, DgjQ, Dgks |
| Slide / pop / bounce / blur-in | none observed in any caption; scale or position animation appears only on large display type (DhDtn numerals scale, Dgks slide on picture whip) | | |

Exit: the references have no fade-outs on captions. v3 fades and pops each caption, which reads as a template.

### 1.6 Emphasis

- Colour: Df94 "has finally" in `#2275FD` (t=33.7); Det5 second lilac line "Eduardo Saverin" (24 to 25 s); red keywords in Dgks at 18.8 s ("and the biggest" red on a talking-head shot); Dgm3 none.
- Size contrast: Dgm3 62 px lead, 165 px keyword (ratio 2.7, "1.6 billion" at 22.3 s, "distribute" large over "our show" small at 19 s, "India" large over "we started in" small at 26.8 s). DgU51 "Palmer" 75 px cap over "LUCKY" 150 px cap (ratio 2.0). DhDtn "Since" 70 px over "2023" 265 px (ratio 3.8).
- Weight and case contrast: DgU51 "He plays the **people** who quietly become them" (Det5 68.0 s, bold stacked), DgpS "IN 3 MONTHS" caps after lowercase lines; serif italic "scratch" against sans caps at 30.9 s.
- Emphasis words are numerals and proper nouns far more often than adjectives: 1.6 billion, 500x, 2023, 0.01%, $748,000, LUCKY, COOLER.

### 1.7 Interaction with footage

| Device | Count (seen) | Where |
|---|---|---|
| Text beside subject, avoiding the face | 7 sequences in Dgm3 (18 s to 40 s), 3 in DgU51 | Dgm3 22.3; DgU51 24.2 |
| Title cards on flat colour (white or near-black) | Det5 3, DgpS 8, Df94 6, DhDtn 5 | Det5 17.2; DgpS 7.1, 11.8, 21.4, 30.9 |
| Lower thirds / name labels | Det5 2 (Garfield plays Eduardo Saverin, 24 to 25 s), DfjvaK 4 (Bill Gates), DgU51 1 | |
| Text between picture layers (behind the subject) | Det5 inverted silhouette at 21.3 s (white cutout in sheet_03) and DgU51 "Palmer LUCKY" has the head overlapping nothing but is composed around it | |
| Kinetic text in layout: scattered words with big gaps | Dgm3 ("hundreds of ... millions of views" spread across the speaker, 30 s), DgjQ "Link in ... below" with a logo between, "( And all of the )" brackets | |
| Annotations: circles, arrows, underline-like highlights | DgpS yellow highlight on "Axionic 1B leads" (40.6 s), DgjQ orange corner handles on a layout (17.8 s), Det5 corner handles on a card (44.7 s), DgU51 red dots on a news clipping (48.4 s) | |
| UI/terminal text | DgjQ 3, Dgks 2 (X post, CRT) | |
| Text-as-shape: ring of distorted "500x" | DgpS 6.0 to 9.5 s | `DgpS8RdAczS/sheet_03.jpg` |

---

## 2. EDITING

### 2.1 Rhythm: numbers per reference (`analysis/ref_measure_v4.json`)

| Ref | Duration s | Cuts | Cuts/min | ASL s | Median shot s | Longest shot s | Words/s |
|---|---|---|---|---|---|---|---|
| DdR32Wpy4mg | 51.8 | 74 | 85.7 | 0.69 | 0.44 | 7.7 | 2.84 |
| DeppenJMfjv | 27.9 | 37 | 79.6 | 0.73 | 0.58 | 3.7 | 1.79 |
| Det5j7eum6i | 69.0 | 58 | 50.5 | 1.17 | 0.73 | 8.6 | 2.85 |
| Df94xUysQpS | 129.8 | 41 | 19.0 | 3.09 | 0.90 | 22.0 | 2.47 |
| DfjvaKBRf1z | 74.3 | 101 | 81.6 | 0.73 | 0.33 | 5.9 | 1.72 |
| DgjQ0LCogNR | 31.9 | 26 | 48.9 | 1.18 | 0.50 | 4.8 | 2.77 |
| Dgks-ZTIi4_ | 75.8 | 163 | 129.0 | 0.46 | 0.20 | 2.9 | 3.27 |
| Dgm3V8hxY3I | 40.4 | 84 | 124.6 | 0.48 | 0.10 | 7.2 | 3.58 |
| DgpS8RdAczS | 57.5 | 37 | 38.6 | 1.51 | 0.75 | 7.3 | 2.08 |
| DgU51NNIBcL | 71.7 | 65 | 54.4 | 1.09 | 0.67 | 10.1 | 2.11 |
| DhDtnooTyWW | 36.9 | 36 | 58.5 | 1.00 | 0.70 | 3.0 | 2.84 |

Totals: 722 cuts in 666.9 s = 65 cuts/min, median per reference 58.5. Cut detector over-segments flash and morph frames (1-frame "shots" in Dgks and Dgm3 are partly transition frames), so use median shot and cuts/min as ranges rather than exact values. The mix inside one video is bimodal: bursts of 0.1 to 0.4 s cuts (Dgks 94 of 164 shots under 0.3 s; Dgm3 67 of 85) separated by 3 to 8 s holds on a hero card or a long take (DgpS 7 shots at or above 3 s, Df94 15). Rule: short shots carry the list/montage lines, long holds carry the thesis lines.

### 2.2 Cut vs speech and vs audio (`ref_measure.py`)

| Ref | Cuts within +-3 frames of a word onset | Chance baseline | Gain (points) | Cuts within +-3 frames of an audio onset | Chance | Cuts inside a spoken word |
|---|---|---|---|---|---|---|
| DdR32 | 56.8% | 53.8 | +3 | 63.5% | 50.2 | 66 of 74 |
| Deppen | 37.8% | 28.9 | +9 | 40.5% | 37.8 | 33 of 37 |
| Det5 | 67.2% | 52.3 | +15 | 65.5% | 51.6 | 49 of 58 |
| Df94 | 31.7% | 51.4 | -20 | 48.8% | 53.5 | 38 of 41 |
| DfjvaK | 41.6% | 41.3 | 0 | 57.4% | 54.3 | 88 of 101 |
| DgjQ | 84.6% | 60.9 | +24 | 61.5% | 53.1 | 19 of 26 |
| Dgks | 76.1% | 66.3 | +10 | 71.8% | 60.6 | 131 of 163 |
| Dgm3 | 39.3% | 34.2 | +5 | 33.3% | 27.2 | 67 of 84 |
| DgpS | 54.1% | 33.5 | +21 | 56.8% | 48.2 | 29 of 37 |
| DgU51 | 43.1% | 32.1 | +11 | 73.8% | 50.7 | 60 of 65 |
| DhDtn | 41.7% | 53.0 | -11 | 41.7% | 48.0 | 26 of 36 |

Reading: the tightly cut, music-driven or kinetic references (DgjQ, DgpS, Det5, Dgks, DgU51) put roughly half their cuts on word or beat onsets, with a 10 to 24 point gain over chance; the explainer (Df94) and slower pieces do not. Audio-onset alignment, which mixes speech and music, is above chance for 8 of 11. Only 1 to 14% of cuts are in true pauses (cuts_in_pause field), so about 84% of cuts have speech continuing across them. These are J/L cuts by default: the voice keeps going while the picture changes, e.g. DfjvaK 20.9 s Facebook UI under the line "portrayed now it", Df94 31 to 40 s cutaway to isometric diagrams during unbroken narration.

### 2.3 What hides a cut (transition mix)

Classified at each detected cut by luma flash/dip, sharpness dip (blur), multi-frame difference (morph/dissolve) or none (`ref_edit.py`, heuristic, treat as ratios): over 722 cuts, **hard cut 357 (49%)**, **dissolve/morph 177 (25%)**, **flash or luma dip 98 (14%)**, **blur whip/zoom 90 (12%)**. Per reference the hard-cut share is: DfjvaK 76%, DgjQ 77%, Dgm3 66%, DgU51 58%, Det5 64%; and lowest in Df94 (17%, morph/whip dominated), Dgks (27%), Deppen (41%), DdR32 (43%).

Concrete devices seen (full-res):
- Rotational/radial blur whip with slit-scan streak: Deppen t=3.43 to 3.67 (trees, `strips/DeppenJMfjv_3.20.png`, resolves in about 7 frames), another vertical slit-scan at 21.2 s ("a builder's brain" to the CT scan, `sheet_01.jpg`).
- Scale-in whip with motion blur: DhDtn t=14.93 to 15.30, the previous shot shrinks inside a white frame over 4 frames, hard cut to the clock face that zooms out 1.6x to 1.0x over 10 frames.
- Rack-focus plate: Dgks t=31.0 to 31.5 background defocused then sharpening under the hero word.
- Associative cut on a vertical thrust: Deppen 6.0 to 7.0 s rocket launch to earth with moon (`sheet_01.jpg`), same frame as a caption change ("change" to "the"). No exact graphic match cut was confirmed in any reference.
- Glitch/noise burst: Dgks t=33.5 analogue static frame between phone shots (`sheet_05.jpg`).
- Whip pans with blur: Dgks 27 shots, Df94 17 (isometric camera moves).
- Hard cut on the caption change: Deppen caption and picture change on the same frame (9.47 s) 28% of the time; DdR32 53%.

### 2.4 Camera and zoom moves on stills and footage

`ref_edit.py` estimated the similarity transform between the first and last frame of 112 shots longer than 0.7 s with enough features: 40 push-ins (scale per second above 1.012), 15 pull-outs, 56 pans (above 1.5% of frame width or height per second; a shot can count as both), the rest static. Typical push-in: scale per second median 1.03 to 1.06 (Det5 1.033, Df94 1.041, DgU51 1.042, Dgks 1.046, DgjQ 1.047, Dgm3 1.062, DhDtn 1.061, Deppen 1.076 short outliers) = +3 to 6% per second. Pull-outs are rare and often belong to a title scale-out (DhDtn 0.84/s). DgpS: all 7 measured shots are static (type cards).
Parallax and 3D: Df94 isometric 3D tower scenes (t=33 to 107 s) use true 3D camera moves over layered objects (towers, circuit-line plate behind), DgjQ card stack with depth fade (t=20 to 26 s), DfjvaK photo collage drifting on a flat sheet (t=3.7 s).
Photo stills (Deppen portraits MLK, Stan Lee, Nolan, Jobs at 7 to 9 s; DdR32 Einstein, Oppenheimer, Gates, Zuckerberg, Musk at 11 to 13 s): slow scale 1.00 to 1.04 over 0.3 to 0.5 s with a B&W grade and film texture; each portrait is held 0.3 to 0.6 s (DdR32 portrait run: 5 portraits in 2.0 s).

### 2.5 Speed ramps and freezes

Frozen runs (at least 8 consecutive frames with luma difference under 0.05): Det5 16, DgpS 26 (type cards), Df94 6, Deppen 4, others 0 to 2. These are mostly static type cards and held stills, not speed-ramped freezes. No time-remapped speed ramp was detected in any reference by frame-difference cadence; Deppen 0.01% counter and Dgks CRT use constant typing speed.

### 2.6 Overlays and grade

| Ref | Look | Measure |
|---|---|---|
| DdR32 | 2.39:1 letterbox, scanlines (visible 4 px horizontal pattern on paper and chest, `fr/DdR32Wpy4mg_14.0.png`), strong vignette, B&W blue-grey | corner/centre luma 0.18, bars 12.8% each, 44% frames near grayscale |
| Deppen | full B&W, paper/scratch texture over footage (visible diagonal fibres at top of d_0060), glow on type | corner/centre 0.66, 68% near grayscale |
| Dgks | warm vignette, heavy defocus, CRT bezel, static | corner/centre 0.50, saturation 0.33 |
| Dgm3 | interview grade warm amber, slight vignette | 0.53 |
| DgU51 | natural documentary colour, teal-orange on b-roll | 0.67, saturation 0.33 |
| Df94, DgpS, DhDtn | clean flat design, no overlays | 1.37, 0.87, 1.06 |
Grain: YouTube compression removes visible grain (temporal noise floor of flat blocks was 0.00 to 0.06 grey levels except Dgks 0.38). Visible overlays I could confirm by eye: scratch/paper (Deppen), scanlines and letterbox (DdR32), CRT screen and noise (Dgks), glow halo (Det5, Deppen), barrel-distorted TV inset with coloured bloom (DhDtn 9.2 to 14.9 s). Light leaks and dust: none seen at full resolution in any reference.

### 2.7 Insets, PiP, split screens, maps, documents

- TV-inset (CRT rounded rectangle with bloom): DhDtn 5 shots (t=9.2 to 14.9 s), Det5 3 TVs on a green-hill wallpaper (3.4 s, parody of "Windows XP").
- Multi-panel PiP with captions and an eye icon connecting frames: DgU51 27 to 30 s ("building ... VR headsets").
- Screen-record and UI: DgjQ 1 to 30 s (typing field, card carousel, Discord end card at 30.2 s), DfjvaKBRf1z Facebook page 20.9 s, Dgks X post with blurred plate and "COOLER" over it (31.2 s), Df94 floating app tiles beside presenter (44 s).
- Blueprint/map-like documents with highlighted headlines and red marker dots: DgU51 48.4 s (blue grid, news clippings with red dots), DgpS benchmark slide with yellow highlighted header at 40.6 s.
- Split screen: Dgks 3.0 s (multi-image tilted grid), Det5 21.3 s (white silhouette cutout), DgU51 none.
- Collage/pile of photos on a flat colour: Det5 27.8 s and 44.7 s, DfjvaK 3.7 s, DgjQ 17.8 s.

### 2.8 B-roll vs narration (10 sampled moments per reference, `an4/<id>/broll.jpg`)

Counts of literal (L), metaphorical or associative (M), pure graphic/text (G) among the 10 sampled lines per reference (110 total), judged against the words within +-1.2 s:

| Ref | L | M | G | Examples (t, spoken, picture) |
|---|---|---|---|---|
| Deppen | 4 | 5 | 1 | 6.6 "change the world": rocket launch (M); 8.4 "known as the builders": Nolan at the camera (L); 10.0 "inside a builder's brain": brain scan (L); 12.2 "something is wired": neuron map (M) |
| DdR32 | 4 | 4 | 2 | 2.4 "very limited": Jobs on a small TV (M); 21.6 "push the edge of technology": earth from orbit (M); 26.3 "moving way faster": founder on camera (L) |
| Det5 | 4 | 2 | 4 | 3.4 "Hollywood needs an actor": TVs on a hill (M); 24.1 "Eduardo Saverin": the film clip (L); 17.2 "Here's the pattern that starts in 2010": white title card (G) |
| Df94 | 3 | 1 | 6 | 6.3 "old rules stop working": presenter with word "Old" (G); 31.0 "gap that governed AI": isometric tower (M); 118 "The question is": presenter and blue title (G) |
| DfjvaK | 3 | 5 | 2 | 33.3 "never moved forward": ape-to-man evolution drawing (M); 48.1 "we didn't just build a tool": word cloud of tools (M); 40.7 "that you call life": Jobs interview (L) |
| DgjQ | 1 | 2 | 7 | 1.6 "Instagram": photo grid (L); 4.8 "visual editor": style frame (M); 14.3 "After Effects": app card (L) |
| Dgks | 4 | 4 | 2 | 11.3 "DiCaprio lost five times": DiCaprio (L); 64.1 "startups don't": explosion (M); 26.4 "Claude was the cool pick": app tiles (L) |
| Dgm3 | 2 | 4 | 4 | 2.0 "content is king": chess pieces (M); 30.0 "hundreds of millions of views": speaker (L); 34.0 "Clipping is the next": particle sphere (M) |
| DgpS | 0 | 2 | 8 | all text cards: 2.4 "the transformer, 2022": abstract metal curves (M) |
| DgU51 | 3 | 4 | 3 | 28.0 "driveway, building VR headsets": three-panel PiP (L); 48.4 "so what does a 24-year-old do next": blueprint clippings (M); 61.3 "military headsets": night vision (L); 35.6 "$2.4 million": banknote (L) |
| DhDtn | 3 | 5 | 2 | 20.2 "freelancing": Wolf of Wall Street office (M, comic); 24.9 "when people ask me what I'm doing": reporter (M) |

Totals over 110 samples: literal 31 (28%), metaphorical or associative 38 (35%), graphic or text card 41 (37%). Literal pictures are used for people and named things (Nolan, DiCaprio, banknote, headset); metaphor and pop-culture film clips carry abstract lines (DhDtn, Dgks, Det5). Source of b-roll: licensed stock/film clips, which v4 cannot reuse (Section 5).

---

## 3. HYPERFRAMES REPRODUCTION SPECS (1920x1080, 30 fps; durations in frames)

Frame time: 1 frame = 33.3 ms. All animation must be seekable GSAP/CSS (no runtime randomness); effects use `gsap.timeline` driven by the compositor. Use Inter and Poppins already in `assets/fonts` (Playfair Display for serif). Add a mono (JetBrains Mono or Space Mono OFL) and Inter Tight only if licence-checked.

**S1 Hard-swap phrase caption (Deppen, Df94, DgU51 small).** One `<div class="cap">` per chunk, `opacity:0` then `gsap.set(el,{opacity:1})` at `t_word - 1 frame` (`tl.set(el,{autoAlpha:1},t-1/30)` and `tl.set(el,{autoAlpha:0},t_next-1/30)`), no easing, no scale. CSS: `font:500 46px/1.1 Poppins; letter-spacing:-0.01em; color:#fff; text-align:center; position:absolute; left:0; right:0; top:956px` (baseline about 1003, bottom margin 65 px); lowercase; `text-shadow:0 2px 24px rgba(12,16,22,.35)` only where background is bright (reference has none, v3 contrast gate needs it). Chunks follow syntax, 1 to 3 words, mean 1.4 to 2.2 words, about 1.0 swap per second.

**S2 Cumulative append with scale contrast (Dgm3, DgU51, DhDtn).** Lead span 62 px Inter 400, `letter-spacing:-0.02em`; keyword span 165 px Inter 500, `letter-spacing:-0.045em`, `line-height:.85`; left anchored at x=190 px, y 300 to 520, positioned on the empty side of the subject. Each word `set` visible on its onset frame (no tween). Keyword splits across 2 swaps ("1." then "1.6 billion").

**S3 Title card, white or ink background (DgpS, Det5, Df94).** Full-frame solid `#0C1016` (v4 ink) with line at left 170 px, vertical centre 49%, Inter 600 at 90 px, tracking -0.04em; the whole line is set in one frame. Alternate card with `#FFFFFF`/paper and black text. Stacked ALL CAPS block (DgpS "ENTIRELY FROM" at about 190 px, 2 lines, tracking -0.05em, line-height .9) on a black rectangle with a serif italic word rotated -12 degrees overlapping its corner.

**S4 Typewriter (DdR32, DgjQ, Dgks).** GSAP `TextPlugin` or per-character spans with `tl.set` per frame: 1 char per 1.2 frames (25 chars/s) after word onset; 3 x 38 px caret `steps(1)` blink every 8 frames; mono 40 px, ink navy `#1B2A55` on a pale `#C9D3E3` paper with 4 px scanline pattern `repeating-linear-gradient`. For the UI-typing variant, rounded field 560x70 px with accent square and arrow.

**S5 Glow counter (Deppen).** Digits Inter/Poppins 500, 160 px (digit height about 85 px at 10:5 x-height), `text-shadow:0 0 18px rgba(255,255,255,.55), 0 0 4px #fff`; characters appended every 10 frames; hard swap to next scene.

**S6 Lower third (Det5).** Two lines at x=104 px, y 810 px: name Poppins 600 60 px white with glow, secondary line 40 px in azure `#5CB6FF`. Enters on the picture cut in 0 frames, holds 36 to 60 frames, hard out.

**S7 Fade-and-scale numerals (DhDtn).** Display numerals Inter 800 italic (`font-style:oblique 10deg`), start scale 1.6, opacity 0.1 (grey), end scale 1.0, opacity 1, 7 frames, `power3.out`; colour inversion with two copies and `clip-path:inset()` against the picture rectangle (white inside, ink outside).

**S8 Hero word over defocused plate (Dgks).** Plate `filter:blur(14px)` animating to `blur(0)` in 12 frames (`power2.out`), hero word Oswald 700 ALL CAPS 160 px tracking -0.01em at x=300, y 49%; small serif aside Playfair 45 px baseline-aligned at the right.

**E1 Cut cadence.** Build every shot as a clip with exact start frame; narration-led cuts at a word onset minus 0 to 3 frames; short-shot montage runs of 0.1 to 0.4 s (3 to 12 frames) for lists; long holds 90 to 240 frames for thesis lines.

**E2 Push-in on stills.** `gsap.fromTo(img,{scale:1.00},{scale:1.04 to 1.06, duration:n/30, ease:'none'})` per second of shot (reference median 1.03 to 1.06 per second); occasional pan 1.5 to 4% of width per second. For parallax: two layers (matted subject, plate) at 1.06 and 1.02 per second.

**E3 Whip/zoom blur transition.** Outgoing last 4 frames: `scale 1 to 1.35`, `filter:blur(0 to 28px)` (use SVG `feGaussianBlur stdDeviation="x 0"` for directional), incoming first 4 frames: `scale 1.35 to 1`, blur 28 to 0, `power3.inOut`; total 8 frames, hard cut between. Rotational variant: add `rotate(0 to 12deg)`.

**E4 Flash/dip.** 2-frame white overlay at 70% (`mix-blend-mode:screen` for flash) or black dip 3 frames centred on the cut.

**E5 Glitch.** Per-frame translateX jitter (+-14 px), RGB split by three tinted copies with `mix-blend-mode:screen`, 4 to 6 frames, deterministic offsets from a lookup table.

**E6 Overlays.** Letterbox bars 138 px each (2.39:1); scanlines `repeating-linear-gradient(0deg,rgba(0,0,0,.18) 0 1px,transparent 1px 4px)`; vignette radial-gradient corner multiply 0.5 to 0.66; film texture: tiled grain PNG generated procedurally by a script (never a downloaded asset) at 8 to 12% opacity, steps(3) offset every 2 frames; glow: duplicate text layer with blur 18 px.

**E7 TV inset.** CSS `border-radius:24px / 18px`, `transform:perspective(900px) rotateX(2deg)`, outer `box-shadow:0 0 70px rgba(255,150,100,.35)` for the warm bloom; picture inside with `object-fit:cover`.

**E8 Picture-in-picture / map / document highlight.** Card on flat colour, drop shadow `0 20px 60px rgba(0,0,0,.25)`; highlight marker = absolutely positioned yellow bar behind the words, `scaleX 0 to 1` in 8 frames from a left origin; corner handles 8x8 px squares in accent; red dot callouts 14 px.

**E9 Isometric 3D object (Df94).** Three.js or CSS 3D (`transform:rotateX(60deg) rotateZ(-45deg)`), flat shaded boxes with 3 face tones (`#9AA5B8`, `#5C6678`, `#3A445A` top), 1.5% circuit-line plate.

### Devices HyperFrames cannot reproduce faithfully, with nearest substitute

| Device | Seen | Why | Substitute |
|---|---|---|---|
| Liquid warp of text ("500x" bulged ring) | DgpS 6.0 to 9.5 s | needs a shader on rasterised text | SVG `feTurbulence + feDisplacementMap` animated by timeline, or a Three.js plane with a displacement shader on a canvas texture |
| Slit-scan and radial rotational blur of live footage | Deppen 3.43 to 3.67, 21.2 | no per-pixel temporal sampling of video | pre-render with ffmpeg (`tmix`, `gblur`, `rotate`) during asset building, or E3 rotational blur crossfade |
| True subject matte (text behind the speaker, inverted silhouette) | Det5 21.3, text weaving through people | no segmentation in the renderer | pre-matted PNG from a licensed still via offline matting; or place text beside the subject |
| Stock film clips and celebrity b-roll | everywhere | licensing, never reuse | CC0/PD footage per brief, graphic recipes |
| Photoreal 3D (isometric servers, earth from orbit) | Df94, Deppen 5.6 s | no 3D renderer pre-built | Three.js flat-shaded primitives; NASA public-domain earth stills with E2 push-in |
| Real film grain, dust, light leaks | DdR32, Deppen | none present in compressed refs beyond texture | procedural noise PNG tile + radial-gradient light leak at 10% in `screen` |
| CRT phosphor and bezel with real curvature | Dgks 34 s, DhDtn | CSS cannot curve video | SVG barrel filter on a still, or pre-warp via ffmpeg `lenscorrection` |
| Speed ramps | none observed | | n/a (use constant speed) |

---

## 4. PER-REFERENCE MEASURED TEXT SUMMARY

| Ref | Main text systems | Size at 1080 (%H) | Position | Words per card | Swap mode | Caption minus word onset |
|---|---|---|---|---|---|---|
| DeppenJMfjv | bottom caption + glow counter | caption 4.3, counter 7.9 | y 91.5 / 52 | 1.7 | hard swap | -50 ms |
| DdR32Wpy4mg | serif caption, typewriter, tiny subtitle | 2.8, 3.3 | y 52 / 39 | 3.2 | hard, typed | +80 ms |
| Det5j7eum6i | glow title, lower third, card, kinetic stack, collage quote | 5.1 (title) | y 58, 75 | 2.8 | hard, append | -2 ms |
| Df94xUysQpS | bottom subtitle, object labels, title cards | 3.4, 5.2 | y 93.5 | 3.9 | hard swap | +30 ms |
| DfjvaKBRf1z | essay line, names, UI | not measured at full-res | various | 2.0 | hard, typed | -17 ms |
| DgjQ0LCogNR | UI typing, opener, cards | 5 (opener) | y 50 | 2.9 | typed | +63 ms |
| Dgks-ZTIi4_ | hero caps + serif aside, tiny caption, CRT | 10.7 (cap height) | y 49 | 2.9 | hard, deblur | 0 ms |
| Dgm3V8hxY3I | two-size append | 5.7 / 11 | y 28 to 50 | 2.1 | append | +7 ms |
| DgpS8RdAczS | full-line cards, caps block, ring | 8.3 | y 49 | 2.3 | hard line | +74 ms |
| DgU51NNIBcL | bold stacked titles, tiny captions | 13.9 (LUCKY cap) / 2.2 | y 44 to 58 / 87 | 2.0 | hard | +27 ms |
| DhDtnooTyWW | oblique display numerals | 37 (cap, 718 px frame) | right of inset | 3.5 | fade 7 frames | -227 ms (n=3, weak) |

Confidence: full-resolution frames and strips viewed for Deppen, DdR32, Det5, Df94, Dgm3, Dgks, DgU51, DgpS, DhDtn. DfjvaKBRf1z and DgjQ0LCogNR were read from 36-frame sheets and 10-moment sheets (480 px cells), so their sizes are estimates.

---

## 5. LIMITS AND KNOWN WEAKNESSES OF THIS STUDY

- Whisper word timestamps come from whisper.cpp cross-attention and can drift by 100 to 300 ms around pauses (Deppen "world......without" is placed at 18.98 s although the speaker pauses until about 22 s). The pause statistics and word-onset offsets are therefore informative at the 3-frame level only for dense speech.
- Cut detection is threshold-based and over-counts effects and fast motion. Hard-cut share and the shot-length extremes should be read as ratios.
- Caption-change detection uses a fixed ROI with a white-text threshold, so it works for Deppen, Df94 and DdR32 and was not run on layouts where text moves (Dgm3, DgU51).
- Overlays are measured on YouTube-compressed copies, which hide grain and dust.
- 8 of the 11 sheets were at 6 fps, so entry animations shorter than 3 frames were checked only with the native-fps strips listed above (Deppen, Dgm3, Det5, DgpS, DhDtn, Dgks).

## 6. QUESTIONS FOR THE USER (not inferable from the files)

1. Which of the 11 references is the primary target for text taste? The references split into two schools: tiny hard-swap lowercase captions (Deppen, Df94, DdR32) and large mixed-size composed text (Dgm3, DgU51, DgpS, DhDtn, Dgks). Reel v4 can use both, but the dominant one decides caption size.
2. Should the reel contain on-screen speaker or screen-recording footage, or only the documentary montage and graphic recipes? Several references depend on interview footage with text composed beside the face (Dgm3, DgU51); we have no licensed equivalent.
3. Letterbox (2.39:1 as in DdR32), black and white grade (Deppen, DdR32), or full colour? The references are split 2 to 9.
4. Is a punchy short-shot rhythm acceptable (median shot 0.4 to 0.7 s, 80+ cuts/min, as DdR32, Deppen, Dgks, Dgm3), or does the reel need to stay near 50 to 60 cuts/min?
5. Is ALL CAPS condensed display type (Dgks "COOLER", DgU51 "LUCKY") acceptable for the brand, given the earlier lowercase brief?
6. Are Helvetica-style fonts that are not in the repo (Inter Tight, Space Mono, Oswald) allowed, if OFL and credited? If not, Inter and Poppins only.
7. May text appear behind or between people in photographs (matte), which needs per-photo matting?
8. Should captions mirror the narration word for word (all references do), or can the reel use partial captions and cards that add information beyond the voice?
9. What is the permitted intensity of glitch, whip and flash? The references use them on 40 to 60% of cuts in Deppen, Df94 and Dgks, but under 25% in DfjvaK, DgjQ, Dgm3.

## 7. PALETTE DECISION

Keep the v3 palette: ink `#0C1016`, paper `#F4F6F8`, azure `#5CB6FF`. Evidence: the references do not share one palette (Deppen and DdR32 are monochrome, Df94 white and blue, Dgks warm black, Dgm3 amber, DgU51 teal-orange), so there is no data that would pull v4 away from the neutral cool direction. What is common across all 11: (a) white or near-white text, measured `#FCFCFC` and `#FFFFFF`; (b) near-black text backgrounds, measured `#110E12` (DgpS), which is within 2 to 4 levels of v3 ink in luminance; (c) one saturated accent per scene on one word or object (measured `#2275FD` in Df94). Therefore: captions over footage use `#FFFFFF` (paper `#F4F6F8` only on light cards and as a card background); azure stays the single accent, used at most on one word or one object per card; cooler ink is retained. The only change is brightness for light-background cards: use `#FFFFFF` for the page and `#0C1016` for text there, as DgpS, Df94 and DhDtn do.

## 8. V4 TARGET VALUES (checked by FEAT-002 and FEAT-003)

| Item | v4 target | Reference basis |
|---|---|---|
| Frame | 1920x1080, 30 fps, 90 to 120 s | brief |
| Narration caption font | Poppins 500 (or Inter 500), lowercase | Deppen d_0060, Df94 33.7 |
| Narration caption size | 46 px (4.3 %H), range 38 to 50 px | Deppen 45 px, Df94 37 px |
| Narration caption position | centre x, text centre y = 91% (top 956 px), bottom margin at least 50 px | Deppen 91.5%, Df94 93.5% |
| Caption colour | `#FFFFFF`, no outline, shadow only `0 2px 24px rgba(12,16,22,.35)` | measured white, no stroke |
| Caption entry / exit | 0 frames (hard swap), appear 1 frame before word onset | Deppen 9.43 to 9.47; offsets -50 to +80 ms |
| Caption chunk size | 1 to 3 words (mean 1.7 to 2.2), about 1 swap per second | words/card 1.7 to 3.9, swaps 0.63 to 1.71 per second |
| Caption timing | median offset to word onset within +-3 frames | all 10 measured refs |
| Text systems per reel | at least 4 (caption, hero keyword, title card, lower third or number), mixed Title/lowercase/ALL CAPS | Det5 6, Dgks 5, DgpS 6 |
| Hero keyword | lead 62 px + keyword 165 px (ratio 2.7), left anchored at x=190 px, y 300 to 520, beside the subject | Dgm3 22.3 |
| Display stack | small word 75 px cap + big word 150 px cap, tracking -0.045 em | DgU51 24.2 |
| Full-line card | Inter 600 about 90 px, left x=170 px, y centre 49%, whole line in 1 frame, ink background | DgpS 21.3 |
| Typewriter | 25 to 30 chars/s, caret 3 x 38 px, mono 40 px, paper `#C9D3E3`, ink `#1B2A55` | DdR32 14.0 |
| Number counter | digit height 85 px, glow 18 px, append every 10 frames | Deppen 1.5 to 3.6 s |
| Lower third | x=104 px, y 810 px, 60 px name + 40 px azure second line, 36 to 60 frames, hard in/out | Det5 24 s |
| Fade-in numerals | 7 frames, scale 1.6 to 1.0 over 10 frames | DhDtn 14.97 to 15.30 |
| Emphasis | max 1 accent word per card, azure `#5CB6FF`; use size contrast first, colour second | Df94 `#2275FD` |
| Text persistence | caption clock independent of cuts; keep text across at least 1 cut in each 4 text cards | Det5 20.43 to 20.47 |
| Cuts per minute | 55 to 65 average, short bursts 0.1 to 0.4 s (3 to 12 frames) for lists, holds 3 to 8 s (90 to 240 frames) on thesis lines | 722 cuts / 667 s = 65; median 58.5 |
| ASL | 0.9 to 1.2 s; median shot 0.5 to 0.7 s | table 2.1 |
| Cuts within +-3 frames of word onset or beat | at least 55% | tight refs 54 to 85% |
| Cuts landing inside narration (J/L) | at least 80% | 84% |
| Transition mix | hard 50%, dissolve or morph 20%, blur whip/zoom 15%, flash/dip 10%, glitch 5% | 49 / 25 / 12 / 14 |
| Whip/zoom transition | 8 frames total (4 out + 4 in), scale 1.35, blur 28 px | Deppen 3.43 to 3.67, DhDtn 14.93 to 15.30 |
| Push-in on stills | +3 to +6% per second, ease none; pan 1.5 to 4% of width per second | median 1.03 to 1.06 per second |
| Photo hold | 0.3 to 0.6 s per portrait in a run, 5 portraits per 2 s | DdR32 11 to 13 s |
| B-roll ratio | literal 28%, metaphor/associative 35%, graphic/text cards 37% | 28 / 35 / 37 |
| Overlays | vignette corner/centre 0.5 to 0.67, film texture 8 to 12%, optional letterbox 138 px bars, scanlines 4 px pitch at 18%; no light leak/dust | table 2.6 |
| Palette | ink `#0C1016`, paper `#F4F6F8`, azure `#5CB6FF`; text `#FFFFFF` | section 7 |
| Safe margins | left/right text at least 104 px, caption bottom at least 50 px | measured 104 to 190 px, 35 to 65 px |
| Frozen frames | none as speed ramps; held cards only | section 2.5 |
