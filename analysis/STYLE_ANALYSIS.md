# Style analysis of the 11 reference posts

Source: Instagram posts downloaded with yt-dlp into `/projects/sandbox/_ref/refs` (outside this repo, never committed).
Used for style study only. No footage, audio or assets from them are reused.
All 11 downloaded; none failed. DhDtnooTyWW got no `.info.json` from yt-dlp (empty media response on the metadata-only pass), so its caption came from the Instagram oEmbed endpoint. Audio was measured; speech was not transcribed. Contact sheets (12 frames each) were viewed for DgU51NNIBcL, Dgks-ZTIi4_, DfjvaKBRf1z and DgjQ0LCogNR only. The other 7 were measured (ffprobe, scene detect, ebur128) and their captions read, not viewed frame by frame.

## Measured

Scene detection: ffmpeg `select=gt(scene,0.3)`. Sub-0.1 s "shots" are transition flashes or fast typographic swaps, so the median is the more honest number.

| Post | Uploader | Res / fps | Dur | Shots | Avg / median shot | Integrated loudness | Topic |
|---|---|---|---|---|---|---|---|
| DhDtnooTyWW | (oEmbed only) | 1268x718 / 30 | 37.0 s | 26 | 1.42 / 1.37 s | -14.6 LUFS | Freelance video editing, "day 1" diary |
| DdR32Wpy4mg | Lightyear Residency | 1916x1078 / 25 | 51.8 s | 63 | 0.82 / 0.48 s | -14.1 | Founder mansion program teaser |
| Dgm3V8hxY3I | Aryan Kole | 1920x1080 / 29.97 | 40.4 s | 32 | 1.26 / 0.10 s | -14.2 | Brand and distribution for companies |
| DgpS8RdAczS | Entrepreneurs First | 1916x1080 / 30 | 57.5 s | 44 | 1.31 / 0.27 s | -14.1 | Axionic Labs, 1B-parameter model |
| Dgks-ZTIi4_ | Metro Media House | 1916x1078 / 25 | 75.8 s | 107 | 0.71 / 0.32 s | -14.4 | a16z built a media empire |
| DgjQ0LCogNR | macan | 1920x1080 / 24 | 31.9 s | 25 | 1.28 / 0.50 s | -14.1 | SaaS motion graphics (After Effects) |
| DgU51NNIBcL | Orgn | 1916x1078 / 30 | 71.7 s | 47 | 1.53 / 1.27 s | -14.1 | Palmer Luckey, Oculus, Anduril |
| Df94xUysQpS | Owled Media | 1920x1080 / 25 | 129.8 s | 14 | 9.27 / 3.80 s | -14.1 | Simplismart $14M Series B film |
| DfjvaKBRf1z | (none) | 1916x1078 / 24 | 74.3 s | 102 | 0.73 / 0.29 s | -14.1 | "Every era has its invention" (Claude) |
| Det5j7eum6i | Multi editors production | 1920x1080 / 30 | 69.0 s | 49 | 1.41 / 1.07 s | -14.1 | Andrew Garfield, Sam Altman film |
| DeppenJMfjv | Aryan Kole | 1920x1080 / 30 | 27.9 s | 32 | 0.87 / 0.43 s | -14.1 | Attention and clipping |

## Findings

- **Format is landscape 16:9, not vertical.** Every reference is about 1920x1080 (one 1268x718). The pipeline is already 1920x1080 at 30 fps, so no canvas change was made. Treat "reel" as the Instagram post format, not 9:16. This deviates from the earlier "1080x1920 unless analysis shows otherwise" assumption, and the analysis does show otherwise.
- **Length:** 28 to 130 s, most 40 to 76 s. Target for ours: 60 to 100 s, inside the user's 1 to 2 minutes.
- **Cutting:** median shot 0.3 to 1.4 s. Fast-cut pieces change image every 0.3 to 0.5 s with typographic beats between. One piece (Df94xUysQpS) is a corporate film with 3.8 s median. Aim for median under 1.5 s with no stretch above about 4 s without motion.
- **Loudness:** nearly all at -14.1 LUFS integrated (Instagram-normalised). The pipeline target of -15 LUFS is close. Use -14.
- **Captions (from viewed sheets):** sans-serif, mostly lowercase, one to three words at a time, placed in the lower-middle or beside the subject, sometimes behind the speaker or as large kinetic type that fills the frame. Key words get weight or size change or a highlight bar (yellow marker on headlines). Word-by-word, synced to narration. Always on.
- **Visual language:** mix of archival or interview footage, UI mockups (browser window with a URL bar, tweet cards, headline cards with a highlighter on the key number), big stat numerals, chapter markers ("01", "02", "ACT II"), blueprint/diagram plates, engraved illustrations, grids and collage transitions. Light backgrounds for editorial beats, near-black for tension.
- **Motion:** push-ins, masked wipes, card slides with soft shadow, text mask reveals, number count-ups, flashes as cut accents.
- **Audio:** voice-over carried by one narrator over a music bed with risers and hits at beat changes; two pieces use interview audio. Not transcribed.
- **Structure:** hook in first 2 s (a claim with a number or name), 3 to 5 beats with a stat card each, a turn ("but"), a payoff line, then a brand outro card (Orgn logo end plate; "thisAtharv" end plate).
- **Common topic across the set:** tech and startup stories told as short documentary-style edits (founders, funding rounds, AI companies, distribution). Several are agency showcase pieces for exactly that genre.

## Synthesis for our reel

Documentary explainer, 1920x1080 at 30 fps, 60 to 100 s, one narrator (Kokoro), original music bed and SFX, always-on lowercase word captions with key-word emphasis, a stat or headline card every beat, fast cuts with a median near 1 s, hook with a number in the first 2 s, Remy (@RemyBriefs) end plate.

## Topic assumption (swappable)

No topic was given. Assumed: **"Instagram sold to Facebook for $1 billion with 13 employees" (April 9, 2012)**, a tech-founder story matching the references' common genre and differing from the ones they cover. Facts checked against the Wikipedia reference list, which cites Forbes, NYT, Reuters, TechCrunch and Business Insider (13 employees, $1B, April 9 2012, $50M raised at $500M valuation days earlier, $7M Benchmark round Feb 2011). Primary articles still need to be fetched and quoted in the fact-check table in the next feature. To swap, replace `script/SCRIPT.md` and `script/` source tables; the scaffold has no topic-specific content except `scripts/verify_sources.py` and one example line in `scripts/common.py`, both to be rewritten.
