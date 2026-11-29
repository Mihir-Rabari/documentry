# SPEC: The $50 Bug

```text
GOAL:    A viewer who knows AI only from headlines leaves able to say one true thing: in 2026
         machines got cheap at finding problems (bugs, proofs, answers), and the hard part is now
         checking, paying for, and ruling on what they find.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps, H.264 MP4, stereo AAC 48 kHz (render delivery quality)
TIME:    420.0 s x 30 fps = 12,600 frames. Acceptable final length 410 to 430 s (6:50 to 7:10).
         Voice is the clock. No BPM: the bed is rhythmic only in chapters 2 and 3.
```

## 1. LOOK (every adjective as a number)

| Item | Value |
|------|-------|
| Medium | Evidence plates: real artefacts (code, clock, chip, substation, calendar, book spines) and data drawn from source numbers, laid on a matte concrete-grey table seen straight down. Each plate is a physical-feeling card with a hard shadow. |
| Ground (light, chapters) | `#D5D9DB` solid, 2.5% monochrome grain (applied in post via `media-treatment`, not CSS filter), no gradient |
| Ground (dark, only for beat 6 and beat 9 night plates) | `#0E1113` with a real photograph filling at least 70% of the frame. Never a bare dark void. |
| Plate (code, paper) | `#F2F3F3`, 12 px corner radius off (0 px: plates are cut square), shadow offset x 10, y 14, blur 28 px, black at 28% |
| Ink | `#0F1214` primary, `#5C6368` secondary (labels, source lines), `#A9AFB3` ghost (dimmed lines) |
| Accent | signal orange `#FF4B1F`, exactly one orange thing per shot (the number, the line, the bar), at full saturation. Never at under 80% opacity. |
| Display face | **League Gothic** (bundled), 400, tracking -1%, sizes in section 3 |
| Text face | **Roboto** (bundled) 400 and 500, tracking 0 |
| Code face | **IBM Plex Mono** (bundled) 400 for real code only, 34 px on 1080, line-height 1.45 |
| Hero fill | the hero of each shot fills at least 40% of frame height or width |
| Vignette | 6% black at the corners, applied to photographic plates only, via `media-treatment` |
| Grain | 2.5% on all plates and photographs. Never on type or charts. |
| Photograph treatment | desaturate to 78% saturation, +4% contrast, no tint (grade via `media-treatment`, not CSS filters) |

## 2. OBJECTS

- **The line of code.** Real OpenBSD `tcp_input.c` text in IBM Plex Mono on a `#F2F3F3` plate, orange 6 px rule under the one line, a file tab above. Required details: line numbers in `#A9AFB3`, a diff-style gutter. A real excerpt from the public `openbsd/src` mirror, not invented code.
- **The clock.** A public-domain photograph of an analog wall clock, hands at 10:09.
- **The chip.** A die photograph from Wikimedia Commons with attribution set in 24 px on the safe margin.
- **The substation.** A public-domain or CC0 photograph, dusk, locked off.
- **The calendar.** A typeset wall-calendar page with paper edge and a ring binding, page tears as hard cuts.
- **Book spines.** 500 typeset spines (title text not readable, 10 greys), plus one orange.
- **Bars, dots, squares, lines.** Drawn in HTML/SVG from the numbers in `SOURCES.md`. Corners square, 0 px radius, 2 px ink outlines where needed.

## 3. TYPE (1920 x 1080)

| Role | Face | Size | Weight | Tracking | Case |
|------|------|------|--------|----------|------|
| Title card | League Gothic | 420 px (39% of frame height) | 400 | -1% | upper |
| Hero number (count-up, stamp) | League Gothic | 360 to 700 px | 400 | -1% | n/a |
| Chapter number and name | Roboto | 36 px | 500 | +1% | sentence |
| Quote card | Roboto | 72 to 80 px | 500 | 0 | sentence |
| Caption under a figure | Roboto | 36 px | 400 | 0 | sentence |
| Source line | Roboto | 24 px | 400 | 0 | sentence, `#5C6368` |
| Code | IBM Plex Mono | 34 px | 400 | 0 | as source |
| Minimum for any text meant to be read | 28 px except source lines (24 px, never the only way to get a fact) |

Text meant to be read holds 0.5 s plus 0.3 s a word. Too many words: cut words, never shrink type.

## 4. GRID AND SAFE AREAS (YouTube 1920 x 1080)

- Canvas 1920 x 1080. 12 columns, 96 px outer margins, 24 px gutters (column width 112 px).
- Title-safe box (80%): x 192 to 1728, y 108 to 972. All key text inside it. Source lines and photo credits may sit at x 96, y 996 (inside the action-safe 90%).
- Never place anything in the bottom-right 360 x 120 px (the YouTube timestamp/overlay and end-screen hotspot), the top-right 200 x 100 px (cards) or the bottom 54 px (progress bar and mobile gestures).
- Asymmetric: the hero sits on a column line, not centred. Left-aligned text at x=192 by default. Centred only for a full-frame single number.
- Mobile check: every figure must read at 640 x 360. Minimum hero stroke 4 px at 1080.

## 5. MOTION (eases by role, as named GSAP curves)

| Role | Curve | Duration |
|------|-------|----------|
| Text enter, wipe | `power3.out` | 0.4 to 0.5 s (12 to 15 frames) |
| Bar rise, figure move | `power3.out` | 0.8 to 1.4 s (24 to 42 f) |
| Counter | `power2.inOut` | 1.2 to 2.5 s (36 to 75 f) |
| Camera push (plates and photographs) | `power2.out` | 4 to 6 s, scale 1.00 to 1.04..1.08 |
| Stamp | `expo.out` | 0.18 s (5 f), scale 1.12 to 1.0 |
| Page tear, hard cut | none (`tl.set`) | 0 to 0.25 s |
| Exit | none: elements are cut or replaced, never faded, except as noted in the storyboard |
| Stagger | 0.12 s (4 f) for lists; 6 to 12 ms for particle fields; 0.35 s for bar series |
| Springs | none. Documentary restraint: nothing bounces. |
| Overshoot | 0% |

- One hero move per shot; secondary moves travel 50 to 70% as far and start 0.1 to 0.2 s later.
- Nothing drifts after landing. A held plate may carry at most a 1% scale drift.
- No looping or breathing animation. No `repeat: -1`.

## 6. EDITING DOCTRINE (the "goat" part, concrete)

Transition codes used in `STORYBOARD.md`:

- **HC**: hard cut, on the stressed syllable of the anchor word, 0 frames of overlap.
- **J-cut**: the next shot's voice or sound starts 0.2 to 0.4 s before its picture.
- **L-cut**: the previous shot's sound continues 0.2 to 0.4 s over the new picture.
- **MC**: match cut: the last frame's hero shape or position is the next frame's hero (the stamp becomes the title, the missing block becomes the orange rule).

Rules:

1. **Cold open before title.** The first 36 s have no title, no logo, no music until the last 5 s. Frame 0 is the code plate with the 1998 stamp (and is the YouTube thumbnail frame candidate).
2. **Cuts follow the voice, not the music.** Cut on the stressed syllable of the anchor word. 60 of 65 shots start on a spoken word or a planned silence.
3. **Punch-ins and parallax only on real photographs** (clock, chip, substation, calendar). Max push 1.00 to 1.08 over 6 s. Plates and charts get no camera move except a 1.00 to 1.05 push when they hold longer than 6 s.
4. **Data graphics animate from real numbers.** Every bar, dot, square and line is drawn from a number in `SOURCES.md` through one data module (`compositions/data.js`). No invented series: where a source does not publish a series, the film shows a labelled pictogram, or a single number.
5. **Silence is a shot.** Planned silences: 1.2 s in beat 1, 3.0 s in beat 6, 1.2 s after the impact in beat 9, 1.0 and 1.2 s in beat 10, and the last 2.5 s hold.
6. **Pacing curve:** quiet (beat 1, 36 s) → build (beats 3 to 5, 163 s) → **valley 1** (beat 6, 15 s, no music) → argument (beats 7 and 8, 101 s) → **peak** (beat 9 at 5:22 to 5:50, the only riser and impact) → **valley 2** (beat 10, 44 s, room tone and a held note) → the last line lands on `report`, then 2.5 s of the line held.
7. **Chapter cards with restraint:** 1.2 s, bottom-left, Roboto 500 36 px with a number, over the first image of the chapter, never a separate full-screen card. 7 chapters (counting the cold open and the final chapter).
8. **Final line lands:** "Someone had to read the report." The hold after it is 2.5 s. No logo, no end card, no "like and subscribe" screen. Source list lives in the description.
9. **Inner builds:** any shot longer than 6 s must introduce something new at least every 3.5 s (a bar, a label, a column), timed to the voice naming it.

### BANNED (the defaults, plus this film's own)

- A dark or navy void as ground with small things floating in it (the dark plates in beats 6 and 9 are full-frame photographs, not voids).
- Glow, bloom, neon, lens flare, particles as decoration, purple or blue gradients, mesh gradients, glass cards.
- A cream or off-white paper ground with serif display, italic accent words, "01 / 02" labels, small mono caps labels, pill chips and buttons.
- Everything centred; everything fading in; everything sliding up.
- Corner labels, frame borders, corner brackets, HUD readouts as decoration. (The small chapter card is a single chapter marker, not a HUD.)
- Three cards in a row, KPI grids, a title over a dimmed screenshot, the logo docked in a corner.
- **A centred stock-photo slideshow.** No image sits unmotivated behind the voice. Each image appears when its name is spoken.
- **Constant Ken Burns on everything.** Camera moves only on photographs, and only per rule 3.
- **Template lower thirds.** Chapter cards are the only lower-left text and are 1.2 s.
- **Identical transitions.** No two adjacent shots use the same transition code and no more than 3 consecutive hard cuts without a J or L cut, MC, or planned silence between them.
- **Stock-robot, brain-circuit, glowing-globe and "hand touching a hologram" imagery.** No human-like robots, no blue neural-net backgrounds, no humans in hoodies at keyboards.
- **Buzzword lists and slogans on screen:** "game changer", "revolutionary", "the future of", "unlock", "in a world".
- **Synthesised dings, chimes, stock whooshes and cinematic booms.** Foley and recorded-style sound only; effects are on-screen caused.
- Any em dash in on-screen text, captions, description or docs.

## 7. SOUND

- **Voice:** Kokoro-82M, one voice for the whole film (candidate `bm_george` or `af_heart`, decided by listening proxy: measured pace, pronunciation of "Mythos", "Fable", "SWE-bench", "OpenBSD" in the TTS feature). Speed 1.05. Target measured rate 2.6 words per second. Planned silences are inserted as real gaps (not baked into the TTS).
- **Mix:** voice at -16 LUFS integrated target for the whole film, true peak at -1 dBTP or lower. Music bed 0.14 under voice, 0.10 in beat 9a, 0 in valley 1. Sidechain-style ducking of 3 dB on each voice phrase with 80 ms attack, 400 ms release (baked into the stems, not a runtime effect).
- **Effects:** 3 to 6 dB over the bed. A repeated sound has 2 or 3 takes rotated. The peak of each clip lands 1 frame (33 ms) after its picture. Every effect has an on-screen cause. No effect without a cause, and none on charts that just fill.
- **Bed:** a slow pulse made from sampled or generated organic sources (plucked wood, felt piano, filtered air), a single drone in beat 1, no stock EDM, no cinematic risers except the one in beat 9.
- **Verification:** no one can listen in the build environment. Sound is validated by measurement (`hyperframes audio --json`, LUFS and true peak, spectrogram energy under 150 Hz and over 2 kHz, silence detection at the planned silences) and the delivery note will say it was measured, not heard.

## 8. CAPTIONS

- No burned-in captions of the full voiceover. The film is argued with figures and sparse text, and burned subtitles collide with the evidence plates.
- A full SRT (`captions/the-50-dollar-bug.srt`) is generated from the transcript and uploaded to YouTube for accessibility. Beat-level phrases appear as on-screen type only where the storyboard says so.
- On-screen quotes use Roboto 500 at 72 to 80 px and never repeat the spoken sentence word for word.

## 9. YOUTUBE PACKAGE

- **Title:** "The $50 Bug: What AI Actually Changed in 2026" (47 characters).
- **Thumbnail (1280 x 720):** concrete `#D5D9DB` ground, "$50" in League Gothic 500 px, `#FF4B1F`, left on a column line; the real line of OpenBSD code, enlarged and cropped, right of it; small text "27 YEARS OLD" in 64 px ink under the number. No face, no arrow, no red circle. Text contrast at least 7:1. It must read at 168 x 94 px.
- **Chapter markers for the description** (each at least 10 s, first at 0:00):

```text
0:00 The bug
0:44 The line
1:42 The year
2:41 The machines
3:26 The power
3:41 The work
4:41 The rules
5:22 The escape
6:16 The check
```

- **Description:** one paragraph, "Facts as of 26 November 2026", the full source list from `script/SOURCES.md` (S1 to S19 with URLs), image and sound credits, and the line "Voiceover generated locally with Kokoro-82M."
- Times above are targets and must be updated from the final render's real beat timestamps.

## 10. SHOTS

The shot-by-shot plan is in `script/STORYBOARD.md` (65 shots, 420.0 s). Beat windows: cold open 0 to 36 s, title 36 to 44, ch.1 44 to 102, ch.2 102 to 161, ch.3 161 to 206, valley 1 206 to 221, ch.4 221 to 281, ch.5 281 to 322, ch.6 322 to 376, valley 2 376 to 420.

### Pacing numbers

| Quantity | Target |
|----------|--------|
| Hard-cut shots | 65 over 420 s, about 9 per minute |
| Shot length | median 6.5 s; shortest 2.0 s; longest 15.0 s (one held quote shot) |
| New element or state on screen | at least one every 3.5 s, about 18 to 22 per minute |
| Planned silences | 6 (listed in rule 5) |
| Words per second | 2.6 spoken |
| Chapters | 7 plus cold open |

## 11. QA (frames to check after the first render)

| Time | Must show |
|------|-----------|
| 0.0 s | the code plate, orange rule under one line, 1998 stamp; not black, not a logo |
| 33.0 s | "$50" stamped in orange at 700 px |
| 40.0 s | title "THE $50 BUG" at 420 px, left aligned at x=192 |
| 52.0 s | the 1,000-square grid with one orange square |
| 135.0 s | the clock photograph with the 50.1% ring |
| 197.0 s | the capex and cash-flow lines crossing, ring on the crossing |
| 210.0 s | the substation photograph and "19.6 GW"; no music energy |
| 277.0 s | two bars, 73 and 23, with the "50 point gap" bracket |
| 327.0 s | the thin orange line crossing the box wall |
| 400.0 s | the essay sentence with "hands off the wheel" underlined, calm |
| 419.0 s | the code line and the "patched" note, held; no logo |

For each: text inside the title-safe box (192 to 1728 by 108 to 972), one orange element, no banned default from section 6. Check loudness on the final render: -16 to -14 LUFS, true peak -1 dBTP or lower, silence detected at the planned silences.
