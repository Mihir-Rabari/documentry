# REVIEW: render and QA

Deliverable: `renders/remy-reel.mp4` (git-ignored; rebuild with the README commands).

## Measured results

| Property | Value |
|---|---|
| Duration | 84.928 s (video 2,546 frames at 30 fps) |
| Video | H.264 High, yuv420p, 1920x1080, 30 fps, crf 27 |
| Audio | AAC LC 256 kb/s, 48 kHz stereo |
| Loudness (ebur128 on the mp4) | -14.1 LUFS integrated, peak -2.3 dBFS |
| Size | 12,176,695 bytes |
| md5 | `92db13f8359b12c110ea09960dfe9a96` |
| Black frames (blackdetect, d=0.1 s) | 0 |

Rendered with `scripts/render_segments.sh 0 2` (three segments of 30, 30 and 24.9 s, 21 to 26 s each), joined with `ffmpeg -f concat -c copy` into `renders/raw.mp4`, then `scripts/finalize.sh` (re-encode at crf 27 and mux `master.wav` through the limiter).

Spot checks: I viewed 12 frames at 1, 5, 10, 15, 22, 30, 38, 46, 54, 62, 70 and 77 s. Captions are present in every frame and sit in the lower third in sync with the cards (for example "thirteen people." under 13 PEOPLE, "mark zuckerberg wrote:" over the quote card). No black or broken frames. Two frames (62 s, 70 s) caught a card mid-entrance (a nearly empty pale panel with only the caption, and a lone "5" numeral); the audio and captions are continuous there, but a human should confirm these are intended entrance beats. I did not listen to the audio; sync is inferred from the captions matching the cards in those frames.

## Deviation from the acceptance criteria

The feature file asked for 1080x1920 at about -15 LUFS. The reference analysis showed every reference is 16:9, so the film is 1920x1080, and the target was set to -14 LUFS to match the references (-14.1 measured). See `analysis/STYLE_ANALYSIS.md`.

## Style analysis summary

11 Instagram posts were downloaded with yt-dlp (outside the repo) and measured with ffprobe, scene detection and ebur128. Findings: all are 16:9 (about 1920x1080); length 28 to 130 s, most 40 to 76 s; median shot 0.3 to 1.4 s; loudness about -14.1 LUFS; lowercase, one to three word captions with key-word highlight; stat and headline cards; a hook with a number in the first 2 s; a brand end plate. Common genre: short documentary-style tech and startup stories. The reel follows this: 60 shots, median about 1.3 s, word captions, stat cards and an end plate. No reference footage, audio or assets are reused.

## Topic assumption and how to swap it

No topic was given. I assumed "Instagram sold to Facebook for about $1 billion with 13 employees (9 April 2012)" because it matches the references' tech-founder genre. To swap: replace `script/SCRIPT.md` and `script/FACTS.md`, update `script/CREDITS.md`, then run the rebuild commands in `README.md`.

## Known gaps

- Only 4 of the 11 reference contact sheets were viewed (DgU51NNIBcL, Dgks-ZTIi4_, DfjvaKBRf1z, DgjQ0LCogNR). The other 7 were measured and their captions read, not viewed. Their audio was not transcribed. DhDtnooTyWW has no yt-dlp metadata (caption came from oEmbed).
- 16:9 was chosen from the measurements. If the user wants a vertical 9:16 cut, the composition needs a layout pass; it is not a resize.
- "13 employees" rests on a Business Insider headline; the body is paywalled, so the count is secondary sourcing.
- The closing date is ambiguous (10-K says August 2012, Wikipedia says 6 September 2012), so the film says only "when the deal closed".
- I found no Binance-era leftovers in the repo (grep for "binance" outside assets and renders returned nothing).
- Only a partial frame review (12 of 2,546 frames) and no listening pass. The earlier feature's mix QA (`assets/audio/mix/levels.png`, `spectrogram.png`) covers levels only.
- No thumbnail was made (optional); `scripts/make_thumbnail.sh` is available.
