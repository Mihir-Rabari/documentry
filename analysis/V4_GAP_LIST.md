# V4 GAP LIST: v3 against STYLE_ANALYSIS_V4.md (sections 3 and 8)

Measured on the v3 baseline (commit ff9f14b) from `script/shots.json`, `scripts/comp_lib.py`, `scripts/recipes.py`, `caps01..08.html`. Each row is a gap and the v4 change that closes it.

| Area | v3 | v4 target (section 8) | Change in v4 |
|---|---|---|---|
| Caption face and size | Poppins 600, 54 px, keyword 73 px | Poppins 500, 46 px, lowercase | `.cp` rewritten in `comp_lib.py` |
| Caption colour | paper `#F4F6F8`, azure keyword at 73 px | `#FFFFFF`, one azure word at most, same size | palette `CAPTION`, keyword colour only |
| Caption position | bottom 173 px, text centre about 85%, scrim 80% | text centre 91% (top 956 px), bottom margin >= 50 px | `top:956px`, lighter bottom gradient only |
| Caption entry and exit | 0.18 s rise-and-fade in, 0.12 s fade out, y 14 px pop | 0 frame hard swap, appears 1 frame before word onset | `tl.set` opacity on frame boundaries, no tween |
| Caption chunking | up to 3 words and 22 chars, breaks at punctuation and gaps | 1 to 3 words, mean 1.7 to 2.2, syntax boundaries, about 1 swap per second | phrase splitter, 2+2, 2+3, 3+3 patterns |
| Text systems | one (bottom caption) plus kick/num plates in one look | at least 4 systems, mixed case | hard-swap caption, hero keyword (62/165 px), line card (Inter 600 90 px), typewriter (JetBrains Mono), glow counter, defocus hero (Oswald), oblique numerals, stacked caps block, lower third at x=104 y=810 |
| Text clock | text lives inside each picture shot, dies with the cut | text persists across at least 1 cut in each 4 text cards | text overlay element per group, picture cuts underneath (`bgcut` pieces) |
| Annotations | marker sweep on one document | circles, arrows, underlines, corner handles | SVG circle draw on `doc`, arrow on `bars`, underline on line cards, corner handles on typed card |
| Cut rhythm | 54 shots, 35.3 cuts/min, ASL 1.70 s, median 1.61 s | 55 to 65 cuts/min, ASL 0.9 to 1.2 s, median 0.5 to 0.7 s, bursts 3 to 12 frames, holds 90 to 240 frames | `shots.py` refine pass: rhythm-cycle splitting at word onsets, three 0.33 s bursts with `imgs:` lists, `hold` shots |
| Cut placement | every cut at a marker (phrase start, onset minus 2.4 frames) | >= 55% within +-3 frames of a word onset, >= 80% inside narration | cut = onset minus 1 or 2 frames, only inside speech |
| Transitions | about 80% hard, rest ink dips | hard 50, dissolve 20, whip/zoom 15, flash/dip 10, glitch 5 | planned per cut in `shots.py` (`tr`), rendered by `comp_lib.py` and the fx layer |
| Whip/zoom | none | 8 frames, scale 1.35, blur 28 px | tween on the media wrapper `.mx` (4 out + 4 in) |
| Camera moves | 6 to 15% scale over the whole shot (about 4 to 9% per second on 1.5 s shots) | +3 to +6% per second, ease none, pans 1.5 to 4% of width per second | push derived from the shot length (4.5% per second), pans bounded |
| Overlays | grain, vignette, chapter flashes with warm light leaks | vignette 0.5 to 0.67, grain 8 to 12%, no light leak, scanlines on screen cards | light leaks removed, flashes only on planned cuts, scanlines on typed card |
| B-roll ratio | graphics 46% of shots (stat, date and others), many long still shots | literal 28, metaphor 35, graphic cards 37 | per-shot `cls` (L, M, G) computed in `shots.py`, line cards and hero cards added, reported by `v4_metrics.py` |
| Sound | whoosh on every cut, thuds on chapters | sound follows the visible device | whoosh only on whips and zooms, flash hit on flashes, glitch burst, typing clicks, hard-cut tick at low gain |
| Thumbnail | Poppins SemiBold, two caps lines | same hero style as the film | stacked 62/165 px lead plus keyword layout, Oswald caps accent |
| Fonts | Poppins, Inter, Playfair | add mono and condensed caps if OFL | JetBrains Mono and Oswald (SIL OFL 1.1) bundled with licences |

Not changed: narration text and audio, facts and sources, media files (no new media), ink/paper/azure palette (study section 7), length (91.7 s).
