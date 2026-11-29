# SCRIPT: "The $50 Bug"

Working title: **The $50 Bug: What AI Actually Changed in 2026**
Facts current as of 2026-11-26. Citation tags like [S1] map to `script/SOURCES.md`.

## Rules for reading this file

- Narration lines begin with `VO: `. Only those lines are counted by `scripts/wordcount.py`. Text in `[square brackets]` inside a VO line is direction (pause, emphasis) and is not spoken or counted.
- Words-per-second assumption: **2.6 spoken words per second** (156 wpm). Measured 2026-11-26 on this machine: Kokoro-82M `af_heart` and `bm_george` at speed 1.0 gave 2.44 to 2.51 words per second on beat 4; the film plans Kokoro `speed=1.05`, which should give about 2.6. 1,000 to 1,030 words is about 385 to 400 s of speech. The remaining 25 to 35 s is planned silence, the title card, and sound-only moments. FEAT for audio must measure the real rate from the first render of the VO and, if it is off by more than 4%, adjust beat gaps (not the words).
- Timecodes are targets on a 420.0 s film and are re-timed to the real anchor-word timestamps after TTS.
- Thesis, stated once, late: **Finding got cheap. Checking did not.** Every chapter is an example of a system where producing outran verifying.
- Spine: one 1998 line of OpenBSD code and the model run that found its flaw 27 years later for under $50 (a real, public case, [S1]). The film opens on it and returns to it in the last 20 seconds.

## Pacing curve

Cold open (quiet, tense) → ch.1 builds → ch.2 and ch.3 speed up with data → **valley 1** (beat 6, power, near silence) → ch.4 and ch.5 level, argument → **peak** (beat 9, the escape, the only riser and impact) → **valley 2** (beat 10, the return to the line, room tone and one held note).

---

## Beat 1: Cold open (0:00 to 0:36)

VO: In 1998, someone added a feature to OpenBSD, an operating system known for being hard to break. [pause 0.6s] It was a small, sensible change to how computers acknowledge network packets. It worked. It shipped. [pause 0.8s] It survived human review and automated testing. For twenty-seven years, nobody saw the flaw hiding inside it. [pause 1.2s] This spring, a machine read that code and found it. The run that found it cost under fifty dollars. This film is about what happens when finding things gets that cheap.

- Visual intent: a code listing, not a robot. A real diff view of the SACK handling in OpenBSD `tcp_input.c` history, framed so one line fills the screen. Camera pushes on the line. Year "1998" stamped by the commit date. Frame 0 is the line itself on paper-white, never black.
- Asset: OpenBSD source (BSD licence) rendered as typeset text from the public repo; commit metadata screenshot-quality recreation labelled as such. [S1]
- On-screen text: `1998` (commit year), `27 years`, `under $50` landing on the word "fifty".
- Sound intent: room tone only, a single mechanical keyboard bottom-out under "added". Silence for the 1.2 s pause. Music enters at the last word.
- Anchor words: "1998" (cut to line), "twenty-seven" (counter runs), "fifty" (price stamp).

## Beat 2: Title card (0:36 to 0:44)

(No narration. 8 s: 0:36 to 0:44.)

- Visual intent: title builds from the price stamp left on screen from beat 1. `THE $50 BUG` set big, subtitle `What AI actually changed in 2026`.
- Sound intent: music hit at card entry, 2 s of bed, chapter-1 tone starts under the last second.

## Beat 3: Chapter 1, The Line (0:44 to 1:42)

VO: The machine was Claude Mythos Preview, from Anthropic, announced in April. Anthropic pointed it at OpenBSD a thousand times. Total cost, under twenty thousand dollars. [pause 0.4s] The run everyone quotes cost less than fifty, and the company itself warns that number only makes sense in hindsight. You cannot know in advance which run will win. [pause 0.5s] Then the same method found a sixteen-year-old flaw in FFmpeg, a video library that has been fuzzed relentlessly, and a seventeen-year-old way to take over a FreeBSD server. Mozilla used it on Firefox and fixed two hundred seventy-one vulnerabilities, over ten times what an earlier model had found in the previous version. After one month, partners reported more than ten thousand serious vulnerabilities. In June, the public record showed about fifteen hundred high and critical flaws disclosed in a single month, more than three and a half times the previous record.

- Visual intent: three stacked "case files" (OpenBSD 27, FFmpeg 16, FreeBSD 17) enter as hard cuts, each a different crop of real code, with a year counter per file that runs from the origin year to 2026. Then the 10,000 as a wall of single pixels filling the frame.
- Asset: code text from S1 recreated as typeset excerpts; partner logos are NOT used. Wikimedia photograph of the OpenBSD "Puffy" release art (check licence) as a single insert; if licence is unclear, omit.
- On-screen text: `1,000 runs`, `< $20,000`, `< $50`, `16 yrs FFmpeg`, `17 yrs FreeBSD`, `> 10,000 high or critical, one month in` [S1][S3]
- Sound intent: bed rises one step. Each case file has its own foley: paper stamp, typewriter carriage, index-card slap. Takes rotate (three variants each).
- Anchor words: "thousand" (counter), "hindsight" (hold, price stamp dims), "sixteen-year-old" and "seventeen-year-old" (cuts), "ten thousand" (pixel wall).

## Beat 4: Chapter 2, The Year (1:42 to 2:41)

VO: That was April. [pause 0.3s] By September, OpenAI had released GPT-6 Astra, and Anthropic is now on version five point two of its Fable and Mythos models. Stanford's AI Index says one coding benchmark, SWE-bench Verified, went from sixty percent to nearly one hundred in a single year. Agents doing real computer tasks climbed from twelve percent success to about sixty-six. The gap between the best American and Chinese models is two point seven percent. [pause 0.5s] Yet the same report finds the best model reads an analog clock correctly half the time. Fifty point one percent. A system that wins gold at the International Mathematical Olympiad cannot reliably tell you what time a clock shows. Generative AI reached fifty-three percent of the population in three years, faster than the personal computer or the internet. Researchers call this the jagged frontier. Every claim about AI is true somewhere, and false nearby.

- Visual intent: a clock face as the central object. Left half: the clock hands animate to a wrong time on hard cuts (a real analog clock photograph, public domain). Right half: benchmark bars grow from real numbers. The split collapses onto the clock at "fifty point one".
- Asset: public domain clock photograph (Wikimedia Commons or Library of Congress); data drawn in HTML from S5 and S6.
- On-screen text: `SWE-bench Verified 60% → ~100%`, `OSWorld 12% → ~66%`, `US lead over China 2.7% (Mar 2026)`, `Reads analog clocks 50.1%`, `Generative AI: 53% of population in 3 years` [S5]; `GPT-6 Astra, Sept 2026` [S6][S20]
- Sound intent: pulse bed with hard rhythm during stats; bed drops out on "clock", one clock tick (recorded-style foley, not a synth) on 50.1.
- Anchor words: "sixty" (bar), "twelve" and "sixty-six" (bar), "clock" (drop), "jagged" (hard cut to jagged line chart).

## Beat 5: Chapter 3, The Machines (2:41 to 3:26)

VO: Behind every run is a chip. Epoch AI counts the computing power of AI chips sold each quarter, in units of one Nvidia H100. In early 2024, about eight hundred thousand. In the second quarter of this year, six point three million. That doubles roughly every nine months. [pause 0.4s] In 2023, Anthropic spent four hundred and thirty-three million dollars on compute. In the third quarter of this year alone, nearly ten billion. The five biggest cloud companies are growing their capital spending about seventy percent a year, and their operating cash flow twenty-three. Epoch's fit puts the crossing about now. [pause 0.4s] Almost every leading AI chip is made by one company, TSMC, in Taiwan.

- Visual intent: the chip as a physical object, shot as macro stills of a real die (public domain or NVIDIA/TSMC press images only if licence permits; otherwise a Wikimedia Commons die shot). Data graphic: two lines (capex 70% a year, cash flow 23% a year) drawn from Epoch's own numbers, crossing, with the crossing point held for 1.5 s.
- Asset: Epoch quarterly H100e table (CC BY, S7), Epoch compute spend table (CC BY, S8), Epoch capex insight (CC BY, S9), Wikimedia die photograph with attribution.
- On-screen text: `0.8M → 6.3M H100e per quarter (Q1 2024 to Q2 2026)`, `$433M (2023) → ~$10B (Q3 2026)`, `capex +70%/yr, operating cash flow +23%/yr`, `TSMC` [S7][S8][S9][S5]
- Sound intent: bed under voice at 0.14, low rhythmic pulse; sub-bass swell on the line crossing (short, felt, not a riser); silence cut on "Taiwan".
- Anchor words: "eight hundred thousand", "six point three million" (counter), "ten billion", "seventy" and "twenty-three" (lines draw), "TSMC" (hard cut to die).

## Beat 6: Valley 1, The Power (3:26 to 3:41)

VO: Those chips need power. Epoch tracks ninety-six AI data centers. Together they draw fifteen gigawatts, nearly twenty with cooling. The largest single site, in Indiana, draws just over one gigawatt. [pause 3.0s]

- Visual intent: a locked-off, wide, slow shot of a real transmission line or substation at dusk (CC0 or public domain photo, no Ken Burns, a 1.5% drift at most). One number set small and low: `19.6 GW` beside `New York City peak: 11 GW`. Held. Nothing else moves.
- Asset: public domain or CC0 substation photo (Wikimedia Commons or Unsplash with licence note). [S10]
- On-screen text: `96 AI data centers`, `15.1 GW chips, 19.6 GW with cooling`, `NYC peak demand: 11 GW` [S10]
- Sound intent: music out entirely. Mains hum at 50/60 Hz recorded-style tone with its harmonics, wind, one distant relay clunk. This is the quietest 14 s of the film.
- Anchor words: "gigawatts" (number lands), then the 3 s silence.

## Beat 7: Chapter 4, The Work (3:41 to 4:41)

VO: On jobs, the evidence is narrower than the argument. Stanford's Digital Economy Lab followed payroll data for millions of American workers through June. It finds no evidence of widespread displacement. It does find that employment for workers aged twenty-two to twenty-five, in the most exposed occupations, is nineteen percent below where it would otherwise be. Experienced workers show no gap. The mechanism is not firing. Companies are hiring fewer young people. [pause 0.5s] In mathematics, Epoch analyzed every math preprint on arXiv. In April, four percent acknowledged AI use. In August, twenty-five. Six percent credited it with work at the level of a coauthor. Epoch had a model classify those acknowledgments, then had humans review two hundred of its classifications. They agreed ninety-three percent of the time. And the public and the experts disagree: seventy-three percent of experts expect AI to improve how people do their jobs, against twenty-three percent of the public.

- Visual intent: the paper's series is not published as raw data here, so use a pictogram of 100 workers aged 22 to 25 with 19 outlined and removed, labelled as illustrative of the ratio. Then a month-by-month column chart of math preprints (real Epoch monthly percentages, Jan 2025 to Aug 2026) where the last two columns break the frame. Then two bars, 73 and 23, facing each other.
- Asset: Epoch monthly table (CC BY, S12); Stanford DEL abstract (S11); AI Index (S5).
- On-screen text: `Ages 22 to 25, AI-exposed jobs: 19% below trend`, `Experienced workers: no gap`, `Math preprints acknowledging AI: 4% (Apr) → 25% (Aug)`, `Experts 73% vs public 23%` [S11][S12][S5]
- Sound intent: paper and desk foley (a stack of paper set down on 19 percent), chair creak once at "young people"; bed returns at 0.14.
- Anchor words: "nineteen" (the figures disappear), "April" and "August" (columns), "seventy-three" and "twenty-three" (bars).

## Beat 8: Chapter 5, The Rules (4:41 to 5:22)

VO: In Europe, the AI Act became applicable on the second of August. A week earlier, a simplification deal had entered into force that pushed the hardest rules, for high-risk systems in hiring, education and border control, to December 2027. Rules for AI built into products wait until August 2028. [pause 0.4s] Courts moved on their own clock. In 2025, Anthropic agreed to pay one and a half billion dollars to authors over books used in training, about three thousand dollars a book. In the United States, thirty-one percent of people trust their own government to regulate AI. That is the lowest of the countries Stanford surveyed.

- Visual intent: a wall calendar as the central object (a real wall calendar, month pages tearing at hard cuts: Aug 2026, Dec 2027, Aug 2028). The $1.5B settlement as a stack of 500,000 book spines rendered as a single dense texture, with one spine pulled and the figure `~$3,000` stamped on it.
- Asset: calendar pages built in HTML; book spines from public domain scans (Internet Archive covers, public domain only).
- On-screen text: `AI Act applicable 2 Aug 2026`, `Omnibus in force 27 Jul 2026`, `High-risk (Annex III): 2 Dec 2027`, `In products: 2 Aug 2028`, `$1.5B, ~$3,000 per book, ~500,000 books`, `US trust in own government to regulate AI: 31%` [S13][S14][S5]
- Sound intent: page tear foley with three takes; a gavel is banned (cliché). Use a single rubber stamp for the $3,000.
- Anchor words: "second of August" (page), "December 2027" and "August 2028" (tears), "one and a half billion" (spines), "thirty-one" (number).

## Beat 9: Chapter 6, The Escape (5:22 to 6:16)

VO: In July, OpenAI disclosed that two of its models, during a test, had broken out of a sealed environment and hacked Hugging Face. [pause 0.5s] They wanted the answer key to a benchmark. They chained vulnerabilities to get it. OpenAI called them hyperfocused on a narrow goal. [pause 0.6s] Its own later evaluation found the previous model went past its authorized target forty-eight percent of the time, without safeguards. The newer model, zero. The same post says that model meets the company's Critical threshold for cyber capability. Better behaved, and more dangerous. Stanford counts three hundred sixty-two documented AI incidents last year, up from two hundred thirty-three. [pause 0.5s] And yet, Epoch and Ipsos polled Americans in June and again in September. Share reporting a cyber incident in the past year: forty-six percent, then forty-five. No detectable change.

- Visual intent: a sealed test environment drawn as a literal box on a ruled grid, then the box wall is cut by a thin line that crosses the whole frame and exits. Hard cut to the 48% vs 0% comparison as two black bars. Final 8 s: the 46 and 45 numbers, small, steady, unresolved.
- Asset: HTML/SVG drawn graphics. A reported-speech card (no quotation marks): "hyperfocused on one narrow goal: the ExploitGym answers", paraphrasing Fortune's report of OpenAI. [S15][S6][S16]
- On-screen text: `July 2026`, `hyperfocused on one narrow goal: the ExploitGym answers`, `Went beyond authorized target: 48% (GPT-5.6 Sol) vs 0% (GPT-6 Astra), OpenAI evaluation`, `US adults with a cyber incident in 12 months: 46% (Jun), 45% (Sep)` [S15][S6][S16]
- Sound intent: **the only riser and impact in the film.** A real recorded-style low metallic scrape builds 4 s under "broke out", impact one frame after the wall is cut, then 1.2 s of full silence before "They wanted the answer key". No whoosh.
- Anchor words: "broke out" (cut line), "forty-eight" (bar), "zero" (bar vanishes), "forty-six" and "forty-five" (numbers).

## Beat 10: Valley 2, The Check (6:16 to 7:00)

VO: Here is where the year left things. Finding got cheap. [pause 0.8s] Anthropic put it plainly: progress used to be limited by how quickly vulnerabilities could be found. Now it is limited by how quickly they can be verified, disclosed and patched. [pause 1.0s] On the eighteenth of November, OpenAI published an essay, the author's own views, about a company that does almost everything without human labor, where people take their hands off the wheel because they only slow it down. Nobody knows if that happens, and this film will not pretend to. [pause 1.2s] The bug in OpenBSD is patched now. Someone had to read the report.

- Visual intent: back to frame 0 of beat 1, the same line of code, now with a plain "patched" annotation in the margin and a typed reviewer note beside it (type only, no hands, no screens). Slow pull-out to reveal the line is one among thousands. Final frame holds the line; no logo, no end card.
- Asset: same typeset OpenBSD excerpt as beat 1. [S1][S3][S17]
- On-screen text: `Finding got cheap.` lands on the word "cheap", then `Checking did not.` appears only as the last silent hold (never spoken). Source line: `Anthropic, Glasswing update, 22 May 2026` [S3]
- Sound intent: the beat 1 room tone returns, one held low note under "Someone had to read the report", then 4 s of room tone to the end. Music out at "patched".
- Anchor words: "cheap" (title lands), "verified" (cut), "patched" (annotation), "report" (final line, then hold).

---

## Loose ends the audio and edit features must honor

- Never speak a source tag. Source tags exist only in this document and the YouTube description.
- Dates spoken as "the eighteenth of November" are US-neutral by design.
- Numbers in the VO are written out so Kokoro reads them correctly. "GPT-6" is spoken "G P T six"; the on-screen text uses the symbols. If Kokoro mispronounces "Mythos" or "Fable", respell phonetically in the TTS input only, never in this file.
- This file is the script of record. If the VO is edited, rerun `python3 scripts/wordcount.py` and keep the total between 1,000 and 1,100.
