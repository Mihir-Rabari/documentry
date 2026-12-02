# STYLE: Remy @RemyBriefs, film 3 (Fern-style calm documentary)

Opposite of film 2: few things on screen, slow, quiet, near-monochrome. Format 1920x1080, 30 fps, about 7 min, YouTube only.

## Palette
- Ink `#0E0E0F` (background), bone `#E9E4D8` (text, lines), grey `#8A867C` (secondary), one muted amber `#D8A24A` (accent: a single line, tick, arc or number per shot at most).
- Images are desaturated (grayscale, contrast 1.05, brightness .8) and sit under a 35% ink scrim.

## Type
- Serif: EB Garamond (titles, labels of events), 30 to 72 px, fade in, never slam.
- Grotesk: Inter, 16 to 22 px, uppercase, letter-spacing .22em, for kickers and source lines.
- Mono (IBM Plex Mono) only for ledgers and document reconstructions.
- Fonts must be in the HyperFrames auto-resolved list (Cormorant, Lora, Newsreader, Source Serif 4, Libre Caslon fail lint; EB Garamond, Playfair Display, Inter pass).

## Surface
- Radial vignette (transparent to 62% black), faint grain layer (opacity .07) drifting 60 px over the shot, no scan lines, no particles, no blobs.
- Burned-in captions are OFF by default (`build_comp.py --captions` turns on small single-sentence subtitles). `script/captions.srt` always ships.

## Camera and motion rules
- Typical shot 8 to 14 s, minimum 6 s except deliberate cuts. Ease `sine.inOut` or `power2.inOut`; a push-in is at most 8% scale over the shot.
- One move per shot (push, drift, dolly or rotation). Text fades 1.2 to 2 s with 10 to 14 px drift. No flashes, no bursts, no shape wipes.
- Transition: 0.8 s dip from ink, same for every shot. Chapter breaks use `negative_space_title`.
- Every shot still has continuous slow movement (grain, drift or camera) so it is never frozen. Motion floor is lower than film 2 (`motion_metric.py --thr 0.3`).

## Sound rules
- VO: Kokoro, slow (speed about .92), pauses of 0.8 to 1.6 s between paragraphs on purpose.
- Music: low drone plus slow pulse, original (numpy), about 25 dB under VO, ducked; stretches of near silence before and after key lines.
- SFX: sparse. Soft room tone, a single low hit on a reveal, paper or tick sounds only where a visual event needs them. Mix target -15 LUFS integrated.

## Legal
- Only original graphics, reconstructions (labelled "Recreated for illustration"), public domain, CC0, CC BY, CC BY-SA (credit on screen via the source line and in `CREDITS.md`/description), or government works. No news photos, article screenshots, or third-party logos beyond nominative text. Attribute allegations; no unattributed accusations against named people.

## Recipes (`scripts/recipes.py`, marker `[S recipe|key:value]`)
| Recipe | Look | Args |
|---|---|---|
| `negative_space_title` | empty frame, hairline, one serif line fading in | text, kicker, size |
| `map_push` | graticule map, slow push to an amber point with a slow ring | x, y (0..1), label |
| `document_reveal` | recreated redacted document drifting up | title, rows (`\|`), redact |
| `timeline_rule` | hairline with dated ticks appearing on VO words | events (`date~label\|...`) |
| `globe_arcs` | Three.js wireframe globe, slow rotation and dolly, amber arcs | arcs (`lat,lon,lat,lon;...`), label |
| `ledger_scroll` | mono rows rising, one row amber | rows, hi |
| `flow_diagram` | boxes and hairline arrows drawn left to right | nodes, text |
| `reconstruction_3d` | Three.js receding frames corridor, camera dolly | label |
| `photo_still` | licensed image, grayscale, slow push, optional line | img, text |

## Three.js
Vendored `assets/vendor/three.min.js` (r160, MIT, `three.LICENSE`), loaded by `index.html`. Scenes are driven by a proxy object tweened on the GSAP timeline with `onUpdate` calling `renderer.render` (see `globe()` and `corridor()` in `scripts/comp_lib.py`), so seeking is deterministic. No `Math.random`, no clocks. Works inside sub-compositions and under `snapshot`.
