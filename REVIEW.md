# REVIEW: v4 render and QA (text and edit grammar from the reference study)

Deliverables (git-ignored): `renders/remy-reel-v4.mp4`, `renders/thumbnail.jpg`. v3 at `/projects/sandbox/remy-reel-v3` is untouched.

Final file: `/projects/sandbox/remy-reel-v4/renders/remy-reel-v4.mp4`

| Property | Value |
|---|---|
| Duration (ffprobe) | 91.655 s |
| Video | H.264, yuv420p, 1920x1080, 30 fps, crf 27 |
| Audio | AAC 256 kb/s, 48 kHz stereo, custom Kokoro voice, music and SFX (`master.wav`) |
| Loudness (ebur128 on the mp4) | -14.1 LUFS integrated, LRA 1.5 LU, peak -2.3 dBFS |
| Size | 22,169,025 bytes |
| md5 | `30ecef50469b6a4dbc73b3dd496cfa68` |
| Thumbnail | `renders/thumbnail.jpg` 1280x720, same hero style as the film: Poppins lead line, Oswald caps keyword `$1 BILLION`, azure rule and subtitle; viewed |

Rendered with `scripts/render_segments.sh 0 3`, joined with `ffmpeg -f concat -c copy`, then `scripts/finalize.sh`. A contact sheet of 16 frames across the final mp4 was viewed.

## Verification

| Check | Result |
|---|---|
| `hyperframes lint` | 0 errors, 15 warnings (timeline_track_too_dense on sub-compositions, same kind as v3) |
| `hyperframes check` | passes |
| `scripts/motion_metric.py --to 91` (default step 1 s, threshold 0.3) | OK, no static 2 s window |
| `scripts/motion_metric.py --step 0.5 --to 91 --thr 1.0` (stricter, README setting) | flags 14.0 s, 50.5 s and 75.5 to 76 s: the three held line cards (`It looked too close to Foursquare.`, `The price moved.`, `So much for not doing many more.`). They are static by design, as in DgpS. Not fixed. |
| `scripts/caption_contrast.py` | PASS, worst 5.12:1 (paper 13+ on footage, azure keyword worst 5.12), mid-frame large text 4.76:1 |
| `scripts/contrast_check.py` | PASS |
| `scripts/verify_media.py` | 21 videos, 30 photos, 0 problems |
| `scripts/verify_sources.py` | 7 of 8 sources OK (fb_news, nyt, tc_deal, bi, wiki, whatsapp, tc_1b). **sec10k (Facebook 10-K, claim C09) was NOT run:** sec.gov requires a real contact in the User-Agent (`SEC_CONTACT`), none is available and none was invented. The script now skips the SEC source with a visible `SKIP` line instead of aborting. The $521 million, $300 million cash and $194 million figures were last verified in v3 against the same URL and the script text is unchanged. |
| Loudness | -14.1 LUFS, peak -2.3 dBFS |
| Real cut detection on the mp4 | 63.5 cuts/min, ASL 0.94 s, median 0.60 s, interval CV 1.03, 44% of intervals <= 0.4 s, 3 designed bursts (9, 13 and 10 photo pieces) plus a fourth run of 5 or more short intervals that an independent scene detector reports near 69 s: four footage pieces of 0.6 to 0.8 s (WhatsApp lead-in, V12, V11, V02, V01) whose dissolves and whips add detected changes. It is not a designed burst, so the film has 3 bursts and the detector can count 4 runs (longest 14), 66% of cuts within 3 frames of an onset (`analysis/V4_MEASURE_COMPARE.md`) |
| Side-by-side comparison frames viewed | caption, hero keyword, display stack, line card, counter, typewriter, lower third, annotation, whip strip, cadence strips |
| `git ls-files` | no mp4, wav or media tracked |

## Comparison results
Full table in `analysis/V4_MEASURE_COMPARE.md`. Summary: caption 46 px Poppins 500, centre y 91.1%, bottom margin 71 px, 0 frames entry and exit, 2.07 words per card, offset +3 ms to word onset; cuts 63.5 per minute, ASL 0.94 s, median shot 0.60 s, interval CV 1.03. The onset figures (66% of cuts within 3 frames on the render, 71% designed; +3 ms caption offset) check the implementation against `words.json`, which the cuts and captions were built from; they are not a reference match. The first render sat at 95%, above every reference (38 to 85%); cuts are now loosened to 66%, inside the 60 to 80% target.

Differences found by comparing and fixed: duplicate caption under composed cards, bottom gradient that greyed the lower third and paper cards (max luma 185, now 255), same-clip cuts invisible to the detector (73 detected of 99 designed, now 97 of 97), words per card 2.27 (now 2.07), weak whip blur. Review round 2: the regular cadence (CV 0.72, no bursts, 95% onset lock) was replaced by three photo bursts, merged thesis holds and loosened J/L cuts (see Edit rhythm below).

## Edit rhythm (review round 2)
- Bursts: three `imgs:` photo runs (`paid for Instagram` 9 cuts, `nearly every Facebook acquisition` 13, `By June twenty eighteen` 10), a cut every 4 to 8 frames on the frame grid, each cut with a pitched tick (`make_sfx.py`, kind `burst`, 32 ticks).
- Distinct images: each burst now draws every piece from its own image (9, 13 and 10 distinct photos; `shots.py` asserts no repeat inside a burst, `v4_metrics.py` reports it). Photos P12, P16 and P28 appear in two bursts, 35 s or more apart.
- Text legibility (review round 3): kicker and sub-labels raised from 20 to 30 px and 35 to 46 px (counter kickers), the defocus hero aside from 45 to 68 px at weight 600 and stacked above the numeral, bars labels 25 to 34 px, doc and date tags 26 to 36 px, source line 28 to 34 px, lower-third role 42 px in white. Frames checked at 1920 x 1080.
- Caption echo: `comp_lib._echo` removes a caption card when all its words are already on screen as a lower third (name, role) or a numeral card (prefix, number, suffix). "mark zuckerberg", "and mike krieger", "one billion" and "a hundred million" no longer repeat.
- SEC check: still not run (no SEC contact available). The $521M and $194M figures are verified against the 10-K in v3 and are labelled so above, not re-verified in this round.
- Holds: picture held across two lines at the Burbn intro, the headline doc, `stock` hero, the 10-K doc, the WhatsApp date card and the `$194M` and `30 million` stats (`hold:1` markers, narration and Whisper words unchanged).
- Onset lock: every third mid-shot cut and every third photo or footage start is moved 5 to 12 frames before (J) or after (L) its word, kept at least 4 frames from any onset. Burst cuts are on the frame grid.
- Result on the render: see `analysis/V4_MEASURE_COMPARE.md`. Plan numbers: `scripts/rhythm_plan.py`.

## Review round 5 fixes (v3 review 2026-12-23-165313)
- Caption echo: `comp_lib` now silences captions for the whole life of any date, split, dots, bars or numeral (`stat` with `num`) card, not only when the words match. "april ninth", "twenty twelve", "users later" and the "five hundred" tail no longer sit under their written forms. Cost: 33% of frames carry a caption.
- Sub-labels: `.kick` is white (was azure); date kickers are 64 px weight 700, split labels 48 px weight 700, other kickers stay 46 px. Checked on frames of the final mp4 at 5.5 s and 72.2 s.
- 41 s run: the single-photo "until then" shot is merged into the burst that follows (17 distinct pieces, pool extended with P14, P13, P17, P18). Checked on a 6 fps sheet of the final mp4, 40.2 to 43.8 s.
- Credit "Per the New York Times" removed from the $100M card (`src` dropped in `SCRIPT.md`). The claim stays in `script/FACTS.md` and the description.
- SEC check: not run. No legitimate SEC contact is available in the environment (`SEC_CONTACT` unset) and none was invented. $521M and $121M stay labelled unverified against sec.gov.
- Known: the 0.07 s "two" caption and the 0.47 s counter kicker at 81 s are check warnings (`line_unread`), not errors.

## Palette
Kept ink `#0C1016`, paper `#F4F6F8`, azure `#5CB6FF`. The 11 references share no hue (monochrome, white and blue, amber, teal-orange), so nothing in the data pulls the film away from the cool neutral direction. What they share: white text (measured `#FCFCFC` to `#FFFFFF`), near-black text backgrounds and one accent on one word or object. Captions are therefore `#FFFFFF`, azure is the single accent. Details in `analysis/STYLE_ANALYSIS_V4.md` section 7.

## Known gaps
- Cut shape: fixed in review round 2 (CV 1.03, 44% of intervals <= 0.4 s, 3 runs of 5 or more). The longest reference runs (20 to 36 cuts) are still longer than the film's 14.
- Device verdicts in the compare table are self-assessed by eye and rated "close", not "match".
- Holds: the 3 to 8 s target is only met up to 3.6 s (4 designed shots of 3 s or more: headline doc, `stock` hero, split card, end plate; 7 intervals of 3 s or more on the detector); narration of other thesis lines is shorter.
- Some photo shots lack the out-whip, and the whip does not rotate or smear like the Deppen one.
- Three held line cards are static (motion metric at the strict setting).
- Counters are captured mid-count in still frames (`10 MI`, `10 MIL`). Checked in the render: S029 at 26.5 s and 26.8 s reads `10 MILLION` (`renders/qa/s029_final.jpg`, git-ignored); the overlay outlasts the 0.57 s shot so the count completes over the next picture.
- No SEC verification (see above).
- No human has listened to the film; voice and music taste are unjudged. 17 of 21 clips are upscaled from 720p. No free-license footage of the 2012 announcement exists; stand-ins are labelled in `CREDITS.md`. "13 employees" rests on secondary sourcing and the closing date is ambiguous. Speed ramps are not implemented. 16:9 only.

## Open questions for the user (STYLE_ANALYSIS_V4.md section 6, still unanswered)
1. Which of the 11 references is the primary target for text taste (tiny hard-swap captions vs large composed text)? The film uses both.
2. Interview or screen-recording footage allowed? None is licensed here.
3. Letterbox, black and white, or full colour? Currently full colour, cool grade.
4. Is the short-shot rhythm (about 64 cuts per minute) acceptable, or should it be faster (80+) like DdR32 and Deppen?
5. Is ALL CAPS condensed display type (Oswald) acceptable for the brand? Used on hero keywords and the thumbnail.
6. Are Oswald and JetBrains Mono (SIL OFL, bundled with licences) allowed?
7. Text behind people (matte) is not used.
8. Should captions mirror the narration word for word? They do, except under composed cards where the card carries the words.
9. How much glitch, whip and flash? Currently about 13% whip and zoom, 10% flash and dip, 5% glitch.
