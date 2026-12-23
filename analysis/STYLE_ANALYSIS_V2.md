# Style analysis v2: all 11 reference edits

Method: every reference (`_ref/refs/<id>.mp4`) was extracted at 1 fps (`_ref/an2/<id>/`), turned into a 24-frame contact sheet (`scripts/ref_study.py`) and viewed. Full-resolution frames were viewed for caption close-ups (DeppenJMfjv, DdR32Wpy4mg, Dgm3V8hxY3I, DgU51NNIBcL, Dgks-ZTIi4_, Det5j7eum6i). Numeric stats (luma percentiles, saturation, dominant colors) come from `_ref/an2/stats.json`. "Cuts" is the ffmpeg scene>0.3 event count, so it over-counts dissolves and flashes slightly. Footage/audio from the references is style input only and is never reused.

Stat key: p5/p50/p95 = luma percentiles (0 to 1), sat = mean HSV saturation, warm = mean R minus mean B (positive is warm).

## Per-reference table

| id | length, fps | cuts | grade (p5 / p50 / p95, sat, warm) | footage / photo / graphic | camera + crops | caption style | transitions + overlays |
|---|---|---|---|---|---|---|---|
| DdR32Wpy4mg | 51.8 s, 25 | 62 | Very dark, deep blacks (0.00 / 0.09 / 0.85), sat 0.20, neutral. Mix of b&w archival and teal/orange-lite modern footage. | ~80% footage (archive TV, launch, planet, offices, interview), 10% photo (Golden Gate), 10% graphic (black type cards) | Slow push-ins on stock; interview in b&w, pillarboxed in a smaller frame with white window edge. Wide 2.39 style letterbox on some shots. | Tiny bottom-center sub, ~2.5% frame height, white, geometric sans, lower-case, no outline, 1 to 2 words, soft fade. Big centered kicker line (all caps, glow) only on title beats. | Hard cuts on beats; hard white flash dissolve (13 to 17 s overexposed bloom) as a chapter break; fade through black. |
| DeppenJMfjv | 27.9 s, 30 | 31 | Monochrome b&w archive (0.00 / 0.10 / 0.95), sat 0.16. Only UI sections are navy/blue. | ~60% archival b&w photo/film (moon, Disney, Matisse, eye), 25% 3D/medical graphic, 15% UI card + white end plate | Fast spin/zoom-in blurs, slow dolly on faces, scale-ins on stock | Bottom-center, ~3% height, white geometric sans (Poppins-like) semi-bold, mixed case, 1 to 3 words, word-by-word pop. Count-up stat in center, 9% height, regular weight, white over b&w footage. | Spin-blur whips, hard cuts every ~1 s, black gaps, shape reveal into end card. Heavy vignette. |
| Det5j7eum6i | 69.0 s, 30 | 48 | Warm, filmic, highlights hot (0.00 / 0.38 / 1.00), sat 0.28, slightly warm (+8). Feature-film clips with natural grade. | ~65% film clips, 20% UI/article mock-ups on white, 15% type card | Clips in TV bezels, picture-in-picture crops, tilt-shift crops of face; slow push-ins. | Two styles: (a) bold 7 to 9% height white Poppins-style word/phrase over footage left-aligned, a keyword in heavier weight, second line in desaturated pastel gradient; (b) tiny 3% bottom sub. Lower-third style name callout (name bold, role small). No outline, relies on a soft darkening. | Glitchy slices, cut-outs/box wipes, collage grids of photos on white, highlighted article headlines (yellow/orange marker highlight), spaced-out letter title card. |
| Df94xUysQpS | 129.8 s, 25 | 13 | Bright, high-key corporate (0.25 / 0.98 / 1.00), sat 0.21, cool (-34). Royal blue #1F5FF0 as brand, white backgrounds. | ~40% talking head on white, ~60% isometric 3D/graphic and UI. 0% real footage. | Static presenter, graphics drift in and parallax. | Bottom-center sub ~2.2% height, grey/blue on white, tiny and weak. Callout headlines blue 8% height. | Smooth push dissolves, blue slab wipes, isometric build-ups. Few cuts (13), long takes. Reference for what NOT to copy: bright blue and white. |
| DfjvaKBRf1z | 74.3 s, 24 | 101 | Mixed: warm sunrise grass, vintage 4:3 TV footage, dark scope shots (0.00 / 0.52 / 0.96), sat 0.26. Muted cream paper `#EFE9DD` plates, black, one orange `#E8762B` accent word. | ~35% footage/archive (fire, smog, LA aerial, Jobs, Gates, Mars rover), 25% photo/illustration (engraving, evolution drawing, paper scans), 40% graphic (sparks, maps, nodes) | Archival clips shown as 4:3 with scanlines inside the frame. Map circles, scientific diagrams. | Serif + sans mix: lowercase light sans with one serif italic keyword (`tool.` in orange), centered at ~4% height; occasional white label box ("The first AI-planned drive on Mars...") with dark text at 2.5%. | Slow dissolves between paper plates, hard cut on footage, dust/grain, fine-line particles, thin vignette. Best match for restrained taste. |
| DgU51NNIBcL | 71.7 s, 30 | 46 | Warm-dark and punchy (0.00 / 0.21 / 0.92), sat 0.32, warm (+6). Red `#D3202F` card, yellow marker highlights. | ~50% footage (film/tv clips, news), 20% photo, 30% graphic (big numerals, type on black, red 01/02 cards) | Fast push, whip-zoom, glitched face slice, camera shake. | One word at a time, centered at ~4% height, white geometric sans medium, no outline, soft shadow; occasional giant word (COOLER) 12% height bold. Pop-in 6 frames. | Face-slice glitch, flash frame, rolling light-leak flares, big numerals "01/02" as chapter slates. |
| DgjQ0LCogNR | 31.9 s, 24 | 24 | Cream paper and dark UI (0.08 / 0.80 / 0.98), sat 0.18, neutral. Cream `#EFE9DA`, near-black, one orange `#F2652B`, Discord blue only for the CTA. | ~15% footage (young creators on laptops, green park), 85% UI mock-ups, typed text, cards | Cards slide and fade in on cream, smooth scale up. | Typewriter caret: `I have to|` large 5 to 8% height, sans medium, dark on cream; on dark shot a yellow-box text field. Letter by letter. | Blur-in/out, card stacks, bracket "( )" cut, fully designed UI. |
| Dgks-ZTIi4_ | 75.8 s, 25 | 106 | Dark teal/warm contrasty (0.00 / 0.16 / 0.90), sat 0.33, warm (+15). Orange-teal on defense shots, flat gold sunset. | ~45% footage (interview, tests, explosions, drone, rally), 30% screenshots (news sites, Kickstarter) on blueprint-blue or white cards, 25% type/logo | Hard push-ins on interview, screenshot "cards" with soft shadows pan + zoom to highlight, title word zooms. | Heavy condensed/bold white type 8 to 12% height, 1 to 3 words, tight leading, mixed weight (Palmer light / LUCKY bold), on footage left or right of subject, soft dark shadow. Key terms yellow marker-highlight on screenshots. | Whip, flash, push-in cards with drop shadow, blueprint grid background (blue `#1D4FA8`). |
| Dgm3V8hxY3I | 40.4 s, 29.97 | 31 | Warm tungsten, low-key (0.01 / 0.17 / 0.94), sat 0.26, warm (+5). Amber `#C9892F` practicals, deep brown shadows. | ~70% interview footage, 10% b-roll (phone, desk night), 20% type cards | Interviews slightly cropped (punch-in 105 to 115%), slow push, dark vignette corners, subject placed right so captions sit left. | Big white sans (Helvetica-like, tight tracking) mixed scale: small connector words 3.5% height, key number/word 12% height ("1.6 billion"), left-aligned in the negative space beside the subject, centered when off-subject. Lowercase, no outline, subtle shadow. Serif display type used once for a title ("king"). | Cuts on the word, type-led "clips are" zoom-through, white card interstitials. |
| DgpS8RdAczS | 57.5 s, 30 | 43 | Mixed archival: film clips, inverted and washed (0.04 / 0.06 / 1.00), sat 0.14; mid-dark, cool lean (-3). White-card sections. | ~55% film clips in tilted TV frames on white, 30% floating photo collages, 15% type | Clips inset in curved-screen frames, orbit of photo thumbnails, slow zoom on cropped TV. | Kinetic type, black on white (and white on footage), 6 to 10% height, mixed weights (regular/bold) and one italic. Words pop on the spoken beat. | Invert flash, ring/orbit of thumbs, timeline-scale reveal, noise overlay. |
| DhDtnooTyWW | 36.9 s, 30 | 25 | Black and white high-key type (0.04 / 0.47 / 1.00), sat 0.24; footage inserts in a 16:9 inset only. | ~15% footage (presenter in blue-ish stage; product), 5% photo, 80% type slides in black/white, a single dark `#111` bg and white `#F5F5F5` bg | Slow tracking/zoom on product, big type scales and crops at frame edge. | Huge Helvetica-like type 10 to 25% height, tight tracking, white on near-black `#111111`; cropped at frame edge on purpose; small 3% subtitle at bottom for the stage footage. | Hard cut on word, type-to-type morph, one pillar zoom-through. |

(DhDtnooTyWW has no `info.json`; analysis is from frames only. DgjQ0LCogNR and Df94xUysQpS are the least documentary, they are product explainers: used only for caption-animation and card-layout ideas.)

## What the 11 references agree on (documentary-edit grammar)

1. Footage and photos carry the story. Type is an overlay, never a replacement. The strong ones (DdR32Wpy4mg, DfjvaKBRf1z, Dgks-ZTIi4_, DgU51NNIBcL) are 50% or more real footage, archive or photo.
2. A cut every 1 to 2 s on average (31 to 106 scene events per minute); long takes only on interviews or on a number being read.
3. Captions are 1 to 3 words, driven by the voice-over word timing, with one scale jump on the keyword. Caption size ranges 2.5% (bottom subtitle) to 12% (key stat). Heavy outlines are absent; legibility comes from a gradient or darkened footage.
4. Color is restrained: footage graded to a shared warm-dark look, one accent (yellow marker, orange word, red card) per film, neutrals for everything else. No neon.
5. Screenshots and articles appear as floating cards with soft shadow, then pan/zoom to the highlighted line.
6. Texture: vignette, subtle grain, occasional light leak or flash for chapter changes.
7. Archive and photos always get slow camera motion (push-in 6 to 12% over the shot).

## DESIGN SPEC (v2)

### Palette (restrained, warm)

| role | name | hex |
|---|---|---|
| background / shadows | ink | `#14110F` |
| raised surface (cards, lower thirds) | soot | `#211D19` |
| primary text | paper | `#F1ECE2` |
| secondary text / labels | stone | `#B9B2A5` |
| single accent (keyword, rules, stat unit) | brass | `#E0B15A` |
| second accent, only on map/graphic fills (<=5% of frame) | oxide | `#B5533C` |
| light card (screenshots, headline plates) | parchment | `#E9E2D3` with ink text `#14110F` |

Rules: no pure `#000` or `#FFF`, no saturated blue, purple, cyan, or magenta. One accent word per caption line at most. Brass is the only highlight color; oxide only in charts.

### Grade (applied to all b-roll and photos, one recipe)

ffmpeg recipe (tested, stored in `_ref/an2/grade_recipe.txt`):

```
curves=all='0/0.07 0.5/0.5 1/0.92',eq=saturation=0.85:contrast=1.04,
colorbalance=rs=0.03:bs=-0.04:rh=0.04:bh=-0.03,vignette=PI/5,noise=alls=6:allf=t
```

Targets: black point lifted to about 7% (shadow tone near `#14110F`, never crushed), highlights capped near 92%, saturation 0.85, slight warm shift. In CSS for the HyperFrames layer: `filter: contrast(1.04) saturate(.85) sepia(.08) brightness(.96)` plus an `ink` multiply overlay at 10% and a radial vignette `radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(20,17,15,.55) 100%)`. Old photos can go full b&w with a paper tint (`#F1ECE2` multiply at 12%).

### Captions

- Font: Poppins or Inter (SemiBold 600) for sans; Fraunces / Playfair-class italic serif only for the single emphasized keyword (optional). Fonts must be embedded or provided locally by the project, never hot-linked.
- Size: base 5.0% of frame height (54 px at 1080), keyword 1.35x (73 px). Stat numerals 11% (120 px).
- Case: sentence case or lowercase, never all caps except for names in lower thirds. Max 3 words (max 22 characters) per card, 2 lines max.
- Position: lower third, horizontally centered, baseline at 84% of height; safe margins 6% left/right, 8% bottom. When the subject occupies the center, move to the empty side as in Dgm3V8hxY3I (left-aligned at 8% margin, 38% height).
- Legibility: bottom gradient scrim from transparent at 62% height to `ink` at 80% alpha at the baseline, plus `text-shadow: 0 2px 14px rgba(20,17,15,.65)`. No stroke outline. Contrast against worst-case backgrounds passes WCAG 4.5:1 (`scripts/contrast_check.py`, output in `analysis/contrast_check.txt`; paper, brass at 80% scrim all >= 4.8:1 even on pure white).
- Highlight rule: the keyword (number, name, or verb that carries the sentence) is `brass`; everything else `paper`. At most one highlighted word per card, and none on cards of 1 word.
- Animation: card in 0.18 s (opacity 0 to 1, y +14 px to 0, `power3.out`), word-synced to the VO word start (card appears at start minus 40 ms), hold, out 0.12 s (opacity). Keyword pops scale 0.92 to 1.0 with `back.out(1.6)`. No typewriter except on chat/UI plates.
- Never overlap a lower third and a caption: lower thirds take the baseline slot and captions shift up 9% height while one is on.

### Lower third and stat card

- Lower third: left 8% margin, baseline at 78% height. A 3 px brass rule (width 72 px), name in Poppins SemiBold 3.8% height `paper`, role in Inter Regular 2.4% `stone`; `soot` at 70% plate only if background is bright. In 0.3 s slide 24 px + fade, hold 2.5 to 3.5 s, out 0.2 s.
- Stat card: centered on a darkened b-roll (ink 55% overlay). Numeral Poppins SemiBold 11% height `paper`, count-up 0.9 s ease-out, unit/label in `brass` 3.2% height, a source line in `stone` 2% height bottom-left (always show source for numbers).
- Document/screenshot card: `parchment` plate, 10 px radius, shadow `0 24px 60px rgba(0,0,0,.45)`, slow 105 to 112% push and a brass marker highlight bar (`#E0B15A` at 45% alpha, multiply) sweeping over the key line in 0.4 s.

### Shot composition and motion

- Mix target: >= 70% real footage or photos (licensed), <= 20% graphic cards, <= 10% type-only beats.
- Average shot 2.2 s, maximum 3.4 s (fixes v1 S048 at 4.7 s). Open each chapter with a wide, close on a detail.
- Ken Burns: photos 106 to 114% over the shot, alternating push-in and slow lateral drift; pans on 3:2 stills at 0.8 to 1.5% of width per second. Video clips: 100 to 106% push only, optional 90 to 95% speed ramp on action.
- Letterbox: not used for the whole film (keep 16:9). Optional 2.39:1 bars on the cold open only.

### Transitions

- Default: hard cut on the VO word or on a sound cue (80% of cuts).
- Dissolve 0.25 s only between photos in the same topic.
- Flash (paper at 70% opacity, 3 frames) at chapter starts only (max 3 in the film).
- Push/whip blur 0.2 s into a stat card (max 4).
- Dip to ink 0.35 s before the end card.

### Texture

- Film grain: noise strength 6/100 temporal (about 2.4% luma RMS), applied to the whole composite incl. cards at 60% strength so the cards sit in the same world.
- Vignette: radial, edges darken 45 to 55% to `ink`, starting at 55% of the radius.
- Dust/light leak: one warm leak overlay at chapter flashes only; none elsewhere.

### Audio hooks (carry over from v1)

Kokoro VO, original music, -14 LUFS, a custom SFX on each cut (whoosh on whips, tick on stat counts, low thud on chapter slates).

### Not to copy

Bright royal-blue brand slabs (Df94xUysQpS), neon gradients, glitch face slices on every beat, giant all-caps kicker text on every shot, and anything from the reference footage/audio itself.
