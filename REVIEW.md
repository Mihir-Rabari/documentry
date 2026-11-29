# REVIEW

Reviewed 2026-11-26 against `script/SPEC.md` with `hyperframes snapshot` at the midpoint of every shot (65 frames, 8 contact sheets), two follow-up snapshot passes after fixes, and 15 frames decoded from the final MP4 (0.3, 33, 40, 52, 98, 131, 139, 177, 210, 250, 300, 332, 366, 400, 424 s). Audio was measured, not listened to.

## Gates
- `lint`: 0 errors, 9 warnings (`timeline_track_too_dense` on every scene file because each holds 5 to 10 shots, and one `duplicate_media_discovery_risk` because the clock photo is used in two shots). Left as is.
- `check --json`: `ok` for lint, runtime, layout, contrast, motion, audio. Zero layout errors, zero contrast warnings. Remaining craft warnings are all `text_below_floor`: the 24 px source and photo credit lines (allowed by SPEC section 3) and the 24 to 30 px code excerpts (decoration, not meant to be read).

## Defects found by looking, and fixed
- Code excerpt text ran past its plate (cold open shot 2, FFmpeg and FreeBSD case files). Plates widened, type reduced to 24 px, excerpt trimmed.
- `/* ... */` inside code excerpts tripped the `visible_markup_comment` error. Escaped in the generator.
- Orange `#FF4B1F` text on concrete measured 2.35:1. Text uses `#DA3A0A` (3.2:1), shapes and rules stay `#FF4B1F`.
- Overlaps flagged by `check`: pixel wall caption, "NEARLY 100%", "4%" label, calendar notes, the 73% bar and its gap label, 362 label over the orange squares, "$1.5B" over the spine wall, 31% label.
- People pictograms overlapped in the small grid (cell 52 px, figure 66 px). Figure geometry now scales with the cell.
- Anchor bug: three `W()` lookups matched an earlier occurrence of the same word ("almost every", "verified", "disclosed"), which hid or mistimed shots. Fixed with `near=` and longer phrases.
- Dead stretches (up to 12 s with no pixel change). Every shot now carries a 1.2% scale drift, within the 1% to 2% tolerance in SPEC section 5.
- Chapter card collided with the calendar plate. Moved to y 905.
- Grade, vignette and grain are applied with `media-treatment` through `scripts/apply_treatment.sh`; the generator rewrites the scene files, so rerun it after `build_comp.py`.

## Known weaknesses (not fixed)
- The 50.1% ring is not exactly concentric with the clock face in the photograph (it is centred on the frame, the clock sits a little left of centre). Reads fine, is not precise.
- The clock photo is 4:3 and sits between two dark side panels, which looks less cinematic than a full-bleed shot. The hands in the photo do not read 10:09, so the film never claims they do.
- Shot 7 of the cold open ("a machine read that code") crops the code plate to one line but the zoom is modest, so the line sits low-left on a large empty ground.
- Several chart shots (SWE-bench, 2.7% bars, quarterly H100e) leave the right third empty until a number lands.
- Images that were not found (breadline, typing pool, switchboard and others) are replaced by typographic or data shots. The NASA night image is not used. Photos appear in about 14 shots.
- The sound cue `flick_april` is timed at 48.4 s (the word "April" in chapter 1) but its cause (math preprint column, April) is on screen at 255 s. Picture at 48.4 s is a small note "Announced April 7, 2026" instead. The matching sound for the 255 s column is the `flick_august` cue only.
- The first full-film `looks` render run in one process stalled at about 3 fps in photo shots and exceeded the 30 minute tool limit, so the film was rendered in fifteen 30 s segments and joined (see README).
- The 6 minute `check` time is a sandbox cost of grading shaders, not a defect.

## Frame checks of the final render
0.3 s code plate with 1998 and orange rule, not black. 33 s `$50` in orange. 40 s title left aligned at x=192. 52 s grid mid-light with one orange square. 98 s CVE bars with the orange June bar. 139 s clock with the ring filling. 210 s substation, no text yet (text lands at "nearly twenty"). 332 s box and the orange line crossing the wall. 400 s essay sentence, calm. 424 s pulled-back code with the patched note and no logo.

## Review v1 follow-up (2026-11-26)

- Clock line: VO now says "cannot reliably tell you what time a clock shows" (no 10:09 claim). Only that sentence was re-synthesized; beats 4 onward shifted by 0.04 s.
- OpenAI quote: the OpenAI page could not be fetched, so the card is reported speech without quotation marks, paraphrasing Fortune.
- Music: MusicGen replaced by an original numpy-synthesized bed (`scripts/make_music.py`), so the upload can be monetized. Not listened to; levels checked by `mix.py` QA (-15 LUFS, -1.5 dBTP).
- 19% graphic: relabelled on screen as a relative gap against less-exposed peers, not 19 of 100 workers removed. The faded figures remain illustrative.
- Credits: CREDITS.md and YOUTUBE.md now list only the 9 images used (generated from the compositions).
- `flick_april` cue: the paper-flick trio was anchored on the first "April" (48 s). It now sits on the math-preprint "April" (257 s). The note at 48 s is timed to the spoken word.
- Empty chart frame at 370 s now has a right-hand label. The non-concentric clock ring is not fixed (the photo's dial is off-centre; the ring is left as is).
- Added `script/captions.srt` and `assets/thumbnail.png` (`scripts/make_extras.py`). Not fixed: nobody has listened to the audio; `delivery`/`--strict` render not run; the 9-photo count stands.
