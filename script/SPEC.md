# SPEC: The Hungry Machine

1920x1080, 30 fps, about 415 s. Fresh brief from the viewer: more motion design, more captions, nothing static or dull. Fixes from the previous film's review: no low-drift shots, no empty right third on charts, no dead stretches, more than 9 photos, many more captions.

## 1. Look

- Palette: ink `#0B0F14`, paper `#F4F1EA`, hot `#FF5A1F` (accent for numbers), cyan `#19D3F3` (data), amber `#FFC233` (power), signal green `#3BE38A` (positive).
- Type: League Gothic for numbers and slams, Inter for body and captions, IBM Plex Mono for data labels. Bundled fonts resolved by name.
- Photos are always graded (desaturated 15%, contrast +6%, vignette, grain) and always moving (see motion floor). Text sits on a scrim or a solid plate, never on a bare bright photo.
- Frame is composed in thirds: no shot leaves a third of the frame empty for more than 0.4 s.

## 2. Motion floor (hard rules)

1. Every shot carries a continuous camera or layer move for its whole length: photo scale 1.00 to at least 1.12, or a pan of at least 6% of frame width, or a rotating or scrolling layer. Drift of 1 to 2% is not enough.
2. Every shot has at least 3 timed motion events (entry, a mid-shot change, a landing or exit). Shots longer than 3.5 s have a mid-shot event.
3. Shot length is 1.5 to 5.8 s. `scripts/shots.py` reports violations.
4. No hard freeze: counters, tickers, chart lines and background layers keep moving until the cut.
5. Every motion event has a sound cue (`scripts/make_sfx.py`, event list in `assets/audio/sfx_events.json`).
6. Cuts are on the word (picture leads by 0.08 s).

## 3. Captions (always on)

- Word-by-word caption lane from `assets/audio/vo/words.json`: 2 to 4 word phrases, bottom third (y 880 to 1000), Inter 700 52 px, current word in `hot`, previous words in paper. Phrase pops in with a 0.12 s scale-up, exits with a 0.08 s fade. No caption overlaps a chart label or the source line.
- On top of the lane every shot has its own graphic captions: kicker (small caps mono, top left), headline or number, and a data label. The `kicker`, `text`, `label` keys in each shot marker are those strings.
- `script/captions.srt` is generated from the same word timings for upload.
- Photo credit line (mono 22 px) on every photo shot, bottom left, from `assets/MANIFEST.json`.

## 4. Motion recipes

Each shot marker names one recipe. Args come from the marker (`img`, `kicker`, `text`, `label`, `num`, `unit`, `series`, `nodes`).

| Recipe | Count | Definition |
|---|---|---|
| zoom_crop | 4 | Full-bleed photo punches from 1.0 to 1.3 into a detail crop; a rectangular reticle frames the crop target, kicker types on, headline slams in. |
| photo_push | 5 | Slow-fast push (scale 1.0 to 1.2, ease in-out) with parallax text layers sliding the other way. |
| photo_pan | 10 | Photo scaled 1.25 and panned across 20% of its width at constant speed; kicker bar wipes in left, headline rises. |
| photo_mask | 8 | Photo revealed through a moving mask (diagonal slats or expanding circle) while it scales 1.15 to 1.0; text plate slides in. |
| photo_split | 5 | 2 or 3 vertical panels, each a different photo, slide in staggered from alternate edges, each panel drifting in opposite directions; headline across the seam. |
| big_num | 20 | Huge League Gothic number counts up with eased tick (accent colour), unit and label type on, ring or radial rays burst on landing, dimmed moving photo behind. |
| counter_hud | 9 | Number in a HUD frame with corner brackets, scanning line, odometer digits; side stat chips scroll in. |
| type | 27 | Kinetic typography: each word slams from scale 1.6 to 1 with a blur-out, line-by-line, on a moving photo or gradient field with drifting grid. |
| wall | 4 | Wall of repeated keywords scrolling in alternating directions, glitch bursts, one line lights up as the VO lands. |
| bars | 5 | Full-width horizontal bar chart drawn from `series`, bars grow staggered, values count, right side always carries the label and a callout. |
| line | 4 | Line chart draws left to right with glowing head, gridlines, end dot pulses, end label and annual callout; fills the whole frame width. |
| rank | 1 | Top-10 bars from Epoch data (`top10_mw`) race into rank order, names and MW count; total tile on the right. |
| grid | 3 | Grid of units (homes or cells) fills with an accelerating ratchet, counter in the corner, final cell highlighted. |
| compare | 2 | Two bars or tiles from opposite sides, ratio badge pops, tiny slice highlighted with a magnifier. |
| diagram | 2 | Node-link flow (`nodes`) drawn with traveling pulses along the links, node labels pop in order. |
| ticker | 1 | Horizontal ticker of names at two speeds over a moving photo, one name flashes. |
| timeline | 1 | Dated markers slide along a rail with a moving playhead. |
| chapter | 6 | Chapter numeral wipes in big, title splits and slides, photo behind scales; 1.2 s. |
| title | 1 | Title assembled letter by letter with a light sweep over a push-in on the racks. |
| end | 1 | Title returns small, source line, push out. |
| credits | 1 | Scrolling photo credits and sources, photo mosaic drifting behind. |

## 5. Sound

Synthesized only. Voice: Kokoro bm_george, speed 1.0. Music: original numpy bed, 108 BPM A minor, continuous. SFX: one cue family per recipe (see `assets/audio/sfx/CUES.md`). Mix target -15 LUFS, true peak <= -1.5 dBTP. No bed gap over 0.5 s below -50 dBFS.

## 6. Data series for charts (`scripts/comp_data.py`, FEAT-002)

- `top10_mw`, `country_gw`: computed from Epoch's CSV (see SOURCES S2).
- `anthropic_spend`: $433M (2023) and $9,863M (Q3 2026), exact endpoints only, intermediate points labelled illustrative or omitted.
- `chip_capacity`: 2.5x per year trend line, labelled as a trend.
- `broadcom_tpu`: Q2 about 1 million and Q3 about 2 million H100e (Epoch states "doubled ... reaching 2 million").
- `dram_price`: +172% over 2025, drawn as an index from 100 to 272, labelled as an index.
- `dram_price_after`: the same index easing after March 2026, labelled illustrative (Wikipedia gives only the direction).
- `pc_forecast`: -10 to -11% bar. `us_water_gal`: 17 and nearly 80 billion gallons.
- `agent_spend`: doubling monthly drawn as an exponential, labelled as a fit.
