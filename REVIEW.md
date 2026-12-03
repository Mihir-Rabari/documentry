# REVIEW: fact-check and QA (final)

Deliverable: `renders/remy-binance-heist.mp4` (git-ignored, rebuild with the README commands).

| Property | Value |
|---|---|
| Duration | 438.06 s (7:18); video stream 438.03 s, 13,141 frames |
| Video | H.264 High, yuv420p, 1920x1080, 30 fps, crf 27 |
| Audio | AAC LC 256 kb/s, 48 kHz stereo |
| Loudness (ebur128 on the mp4) | -15.0 LUFS integrated, LRA 2.3 LU, true peak -2.0 dBFS |
| Size | 125,631,483 bytes |
| md5 | `d11b37c0dfc9c1df89a6cfcc6f7b819c` |

Facts current as of 2026-12-02. Sources re-opened on **2026-12-03** with `scripts/verify_sources.py` (curl, key phrases checked on the live page) and, where curl was blocked, with a browser-like fetcher. Claim IDs and full quotes are in `script/FACTS.md`; URLs in `script/SOURCES.md`.

## On-screen and spoken claim to source

| Beat | On-screen or spoken claim | Claim ID | Source | Checked 2026-12-03 |
|---|---|---|---|---|
| 1 | $6.3 BILLION, BINANCE, 29 OCTOBER 2026 | C01 | TRM, Elliptic, Bitcoin Magazine | TRM "6.36 billion", Elliptic "$6.4 billion", Bitcoin Magazine "6.34 billion" all on live pages. Film says "about 6.3", matches |
| 1 | 20:05 UTC first transfers, 20:25 UTC most funds gone, "about twenty minutes" | C03, C04 | TRM, WIRED, NPR | TRM "20:05" and WIRED/NPR "20 minutes" found. 20:25 is our derived label (20:05 + 20 min), as noted in FACTS |
| 1 | "World's largest crypto exchange" | C02 | TRM, CNBC, Guardian, NBC | Guardian and NBC live text say "world's largest cryptocurrency/crypto exchange". Matches |
| 3 | It was a Thursday | C05 | NPR, PBS | Both say "Thursday". 29 Oct 2026 is a Thursday. Matches |
| 3 | Ten blockchains, one attacker | C06 | TRM (Elliptic counts 11) | TRM "ten blockchains", "single attacker" found. Attributed to TRM on screen. Matches |
| 3 | Ledger: XRP 20:05, Solana 20:10, Bitcoin 20:20, ~20:22 Tron, ~20:24 Ethereum, 23:05 Avalanche and Polygon | C07 | TRM, Elliptic | TRM: "Solana and Optimism followed shortly after 20:10", "At 20:20 UTC, a Binance Bitcoin hot wallet", Tron "within two minutes", "23:05 UTC ... Avalanche and Polygon". Elliptic: "single transaction at 20:24 UTC". Tilde marks derived times. Matches |
| 3 | EIP-7702, 50 signed authorizations, hot wallet runs attacker code | C08 | TRM, Elliptic, BleepingComputer | TRM "50 authorizations", Bleeping "EIP-7702" found. Matches |
| 3 | A hot wallet is kept online to process withdrawals | C09 | TRM | TRM "process customer withdrawals" found. Matches |
| 3 | SUSPENDED; Binance said it was investigating a potential security issue | C10 | TRM, CNBC 29 Oct | TRM "potential security issue" found; CNBC 29 Oct page loads (HTTP 200). Matches |
| 4 | JUNE TO OCTOBER 2026; report of 3 November; plan began in June | C11, C46 | Guardian, NBC, CNBC | Guardian (browser fetch, curl 403) "began with an inadvertent download of malware in June"; NBC "in June". Matches |
| 4 | Reconstruction, June: AI coding tool, ad, tampered version, detected, device replaced, role exposed | C12 | NBC, CNBC, Fortune | NBC: "advertisement for a tampered version of a coding tool in June", "detected this, replaced the device", role "exposed". CNBC "AI coding tool" found. Matches |
| 4 | Job platform, video interview, second interview, coding task; malware not detected | C13 | Fortune, Guardian, Bleeping | Fortune "project director", "fictitious company"; Guardian "legitimate job-hunting platform", "first-round video interview". Matches. Film says "a job platform" (Fortune: executives named LinkedIn) |
| 4 | Reconstruction, 20 October: engineers A, B, C, internal AI tool, container deploy token | C14, C17 | Fortune, NBC, Guardian | Fortune: "wallet devops engineer A and another wallet software engineer C", "container deployment permission token"; NBC "On Oct. 20 ... internal AI tool". Matches |
| 4 | Wallet signing service | C15 | BleepingComputer | "wallet signing service" found. Matches |
| 4 | "THIS SHOULD NOT HAVE HAPPENED", Binance, 3 November | C16 | Guardian, NBC | Exact quote on both live pages. Matches |
| 5 | 29 OCTOBER TO 23 NOVEMBER | C22 | Bleeping, TRM, Bitcoin Magazine | Dates confirmed (see C22 row) |
| 5 | At least 36 hours of preparation, mixing service, rehearsal | C18 | TRM, Elliptic | TRM "36 hours", Elliptic "Tornado Cash" found. Matches |
| 5 | Tether, Circle, Ripple, World Liberty Financial froze; about $2.7 billion frozen, per TRM | C19 | TRM | TRM "about USD 2.7 billion frozen onchain as of 00:30 UTC" and the four issuers named. Matches |
| 5 | Stablecoin can be frozen; ether and bitcoin have no issuer; sold at a discount of more than 10% for ether | C20 | TRM, Elliptic | TRM "325 million USDT ... about 122,300 ETH", "more than 10%". Matches |
| 5 | Thousands of addresses, self-made tokens, chained swaps (TRM, Elliptic, Chainalysis) | C21 | TRM update, BBC | TRM update "self-minted" found. Matches |
| 5 | Timeline: 29 Oct theft, 31 Oct FBI lists addresses, 3 Nov TRM new routes, 23 Nov forfeiture filed | C22 | Bleeping FBI, TRM update, Bitcoin Magazine | Bleeping "628" addresses; TRM update "November 3"; DOJ filing reported 24 Nov for Monday 23 Nov. Matches |
| 5 | Reconstruction, 23 November: civil forfeiture complaint, US District Court D.C., USDC at 36 addresses, about $1.1 billion | C23 | Bitcoin Magazine, Insurance Business | "District of Columbia", "36 addresses across 18 blockchains", "1.1 billion". Matches |
| 5 | More than $2.9 billion frozen, seized or returned since the attack, per the DOJ | C23 | Bitcoin Magazine, Insurance Business | "helped freeze, seize or return more than $2.9 billion". Matches |
| 6 | IV. THE WITHDRAWALS, 29 OCTOBER TO 26 NOVEMBER | C10, C24, C31 | TRM, Bitcoin Magazine | **Defect fixed**: the kicker said "30 October". Withdrawals were suspended on the evening of 29 Oct UTC (TRM). Changed to 29 October and re-rendered |
| 6 | Binance paused customer withdrawals | C24 | Bitcoin Magazine, Fortune | "stopped all customer withdrawals for two days" (Reuters via Bitcoin Magazine). Matches |
| 6 | About 90% backed on Saturday; SAFU, futures insurance fund, corporate treasury | C25 | CNBC 31 Oct, PBS | CNBC "90%", "Secure Asset Fund for Users", "insurance fund", "treasury". Matches |
| 6 | 1 NOVEMBER, withdrawals begin to reopen | C26 | CNBC, BBC | CNBC "Binance said Sunday that it has resumed withdrawals"; BBC "as it reopened on Sunday". Matches. Fortune says "re-enabled them on Saturday"; the film follows CNBC and BBC |
| 6 | $4.65B out, $1.01B in, $3.64B net, 06:00 to 15:30 GMT, first nine and a half hours | C27, C28 | BBC (Binance post) | "4.649 billion", "1.01 billion", "3.64 billion" found. Matches |
| 6 | Just over 2% of $171 billion in assets | C29 | BBC | "just over 2%", "171bn". Matches |
| 6 | 12 Nov losses fully covered ($6.34B); 26 Nov suspension lifted | C30, C31 | Bitcoin Magazine, Yahoo | "6.34 billion", "fully lifted"; Yahoo dated "November 12". Matches. Yahoo's word "recovered" is not used |
| 6 | Nine days later, a new CFO, planned more than six months before | C32 | Fox Business | "nine days", "six months". Matches |
| 7 | V. WHO, attribution as of 2 December | C33 | | Framing label |
| 7 | Reconstruction, FBI statement: 31 Oct 2026, North Korea responsible, TraderTraitor, 628 addresses, partners asked to block | C33 | Bleeping FBI, PBS, Nextgov | Bleeping: "was responsible for the theft", "TraderTraitor", "628", agencies "asking ... to block transactions". Matches |
| 7 | TRM Labs and Elliptic had pointed to the same group earlier | C33 | TRM, Elliptic | TRM page (30 Oct) "attributes this attack to TraderTraitor"; Elliptic "had assessed TraderTraitor as the likely perpetrator before the announcement". Matches |
| 7 | "ABSURD RHETORIC", North Korea via state media, 3 November; North Korea denies it | C35 | Guardian, BBC | Both quote "absurd rhetoric" via KCNA. The Guardian identifies the speaker as a ruling party official; the film says "a senior official" and does not name her. Matches |
| 7 | Co-CEO did not himself name North Korea | C36 | CNBC | "did not attribute" found. Matches |
| 7 | An initial report; an independent expert is reviewing | C37 | NBC, CNBC | NBC "initial report", CNBC "independent expert". Matches |
| 7 | COVERED IS NOT RECOVERED; Binance replaced customer assets from its own funds | C38 | Bitcoin Magazine, CNBC | "Coverage is not the same as recovery"; CNBC "doesn't mean it has recovered". Matches |
| 7 | $2.85 BILLION frozen or intercepted, per Binance, 3 November | C34 | Guardian, Bleeping, Elliptic | Guardian "$2.85bn of the $6.34bn ... frozen or intercepted"; Elliptic "2.85 billion". Matches |
| 8 | Reuters, 6 November: insurers expected to look harder; questions at renewal | C39 | Reuters wire via syndicated copy | "scrutinize", "when they seek new coverage or renew existing policies". Matches |
| 8 | No policy covers a loss this size; many exclude state-backed attacks | C40 | same | "No available crypto insurance could cover", "state-backed". Matches |
| 8 | Laptop, credential, deploy token, signing service; each step used access someone legitimately held | C42 | Fortune, Bleeping | Elements confirmed above; the closing sentence is the film's summary of Binance's account, stated as such |
| 8 | "AUTHENTICATED IS NOT AUTHORIZED", a broker to Insurance Business | C41 | Insurance Business | "authenticated doesn't mean authorized". On screen paraphrased as "is not"; spoken as attributed. Matches |
| 8 | Privileged access, a security writer, HackerNoon | C43 | HackerNoon | Title phrase found. Opinion, labelled as such |
| 9 | No private key leak found, per Binance, early account | C44 | Elliptic | "no evidence of a private key leak". Matches |
| 9 | Attacker got Binance's own systems to sign, per Elliptic | C45 | Elliptic | "sign transactions on their behalf". Matches |
| 9 | The path, not the lock; plan began in June by Binance's account | C46 | Guardian, CNBC | Matches (see beat 4) |

Result of `python3 scripts/verify_sources.py` on 2026-12-03: 23 of 24 sources OK with every key phrase present. The Guardian returns HTTP 403 to curl and was re-read in full with a browser-like fetcher the same day; all four phrases are present. Reuters (login wall) was not re-read directly; the syndicated wire copy was.

## Wording audit

- [x] No sentence names an individual as responsible. A name check on the narration for Teng, Kim, Zhao, CZ, Yuen and Lazarus finds none. Only organisations and a state that denies the claim are named.
- [x] Attribution verbs are present: "says" 11, "said" 11, "according to" 3, "reported" 2, "by Binance's account" 1 (counts from the narration text). On-screen labels carry "PER TRM LABS", "PER BINANCE", "PER ELLIPTIC", "PER THE DOJ".
- [x] "Frozen", "covered" and "recovered": "froze/frozen" is used only for issuer or authority freezes (TRM, DOJ, Binance's $2.85B figure). "Covered" is used only for Binance replacing assets from its own funds, and the film states that this is not recovery. "Recovered" appears only on the COVERED IS NOT RECOVERED card.
- [x] No em dashes in any shipped text: narration (`script/SCRIPT.md`), `captions.srt`, compositions, `index.html`, thumbnail, `YOUTUBE.md`, `CHAPTERS.txt`, `CREDITS.md`, `README.md`, this file. The only em dashes in the repo are in the HyperFrames boilerplate `AGENTS.md` and `CLAUDE.md`, which are not shipped.

## Technical QA

- [x] `npx -y hyperframes@0.9.100 lint`: 0 errors, 0 warnings (20 files). Thumbnail project lint: 0 errors, 0 warnings.
- [x] `npx -y hyperframes@0.9.100 check`: passed, 0 errors, 1 warning `first_frame_empty` (frame 0 is the charcoal background before the cold-open title fades in. This is intended for the calm open; YouTube uses `assets/thumbnail.jpg` as the thumbnail, not frame 0).
- [x] Snapshot contact sheets: every shot was sheeted in FEAT-003. After the VO fix moved shots S007 to S047 by up to 1.1 s, all 41 shots were sheeted again (`scripts/review_snap.py 7 47 14`) and read: no clipped text, no empty frames, labels in place. S024 was re-checked after the kicker fix, both as a snapshot and as a frame of the final mp4 at 225.5 s.
- [x] Mix (`assets/audio/mix/qa.json`): -15.0 LUFS, true peak -1.5 dBTP on master.wav, 0 clipped samples, no unplanned bed gaps, voice 24.7 to 30.6 dB above music per beat.
- [x] Render: one full render (`render --crf 22 --workers 4`, 10 min 55 s, 915.5 MB), then `scripts/finalize.sh` (crf 27 and AAC from master.wav). ffprobe and ebur128 values are in the table at the top.
- [x] Motion: `motion_metric.py --thr 0.3 --video renders/remy-binance-heist.mp4`: 437 frame pairs, min diff 0.38, median 0.94, no 2 s window below 0.30.
- [x] ASR re-run on the final mp4 audio (3 Dec, whisper small.en via hyperframes transcribe, md5 d11b37c0dfc9c1df89a6cfcc6f7b819c): the sentence transcribes as "restored backing for up to 90 percent of the stolen assets", matching the captions and script ("up to ninety percent"). The human listen is still required before upload.
- [x] ASR on the final mp4 audio (whisper-small.en, local): both "hot wallet" sentences transcribe as "hot wallet". Word alignment against the narration gives a similarity of 0.912; the differences are digits written as numerals, spelled-out initialisms (E I P, F B I, U S D C) and spelling variants. "Binance" is transcribed as "By Nance" 8 times, which matches the common "bye-nance" pronunciation.

## Defects found and fixed in FEAT-004

1. VO said "hot wallet" as "heart wallet" (ASR check). `scripts/make_vo.py` now uses en-gb phonemes for sentences containing "hot wallet"; VO, words, shots, sfx, music, mix and compositions were regenerated and the film re-rendered. Shots S007 to S047 moved by up to 1.1 s; total length is unchanged at 438.13 s.
2. Beat 6 title card said "30 OCTOBER TO 26 NOVEMBER". Withdrawals were suspended on 29 October. Fixed to "29 OCTOBER TO 26 NOVEMBER".
3. AAC encode raised true peak to -1.2 dBTP (target -1.5 or lower). `scripts/finalize.sh` now limits the master at -2.4 dBFS with 4x oversampling before the AAC encode: -15.0 LUFS, -2.1 dBTP.
4. `captions.srt`: 88 of 95 cues overlapped the next cue (fixed +0.2 s tail), the first cue started at 0.00 during the 2 s lead silence, and the 14-word cap left a one-word cue ("infrastructure."). `scripts/make_srt.py` now clamps each cue to the next cue's start and to the beat's speech start, and splits long sentences into equal chunks. Result: 95 cues, 0 overlaps.
5. The README pointed at `renders/final.mp4`; the deliverable is now `renders/remy-binance-heist.mp4`.

## Known gaps

- **Nobody has listened to the audio.** It was verified only by ASR (whisper-small.en and whisper-base.en), loudness (ebur128), clipping and silence scans, and the spectrogram and level plots in `assets/audio/mix/`. Pronunciation, music feel and the sound design have not been reviewed by a human ear. Please listen once before upload.
- Binance's own 3 Nov report, the FBI statement and the DOJ complaint were not found as first-party pages; their content comes from direct quotes in several outlets.
- Reuters and the NYT block automated access. The Reuters insurers story was read in a syndicated copy of the wire text; the NYT is not relied on.
- Estimates of the amount differ by source (TRM $6.36B, Elliptic about $6.4B, Binance $6.34B covered, Chainalysis $5.9B via HackerNoon). The film uses "about $6.3 billion".
- The case is still developing. Facts are current as of 2 December 2026; re-check C33, C34 and C23 if upload is delayed.

## Licence table

No third-party images, footage or audio are used (`assets/MANIFEST.json`: 0 images).

| Asset | Origin | Licence |
|---|---|---|
| All film frames and recreated documents | original, project recipes | original |
| Thumbnail | original, `thumbnail/index.html` | original |
| three.js r160 | vendored | MIT |
| GSAP 3.15.0 | vendored `assets/vendor/gsap.min.js` (no CDN at render) | GreenSock Standard "no charge" License, https://gsap.com/standard-license |
| EB Garamond, Inter, IBM Plex Mono | fonts | SIL OFL 1.1 |
| Narration | Kokoro-82M TTS, synthetic voice | Apache-2.0 model |
| Music and sound design | original, synthesized in code | original |

## Review v1 follow-up (2026-12-03)

1. SAFU row now reads "SAFU FUND USED" (C25 gives no amount). Fixed.
2. Narration now says "up to ninety percent" (CNBC: "covered up to 90%"). One sentence re-synthesized; beats 6 to 9 moved 0.08 s earlier, so the render, captions and chapter 6 (5:44) were regenerated.
3. Cold open timeline now reads "20:05 UTC, PER TRM" and "~20:25 UTC, PER TRM". Fixed.
4. NBC and BleepingComputer both say "On Oct. 29 the attacker used the second wallet developer's computer, using stolen credentials from the first wallet developer, and triggered a malicious script". Date evidence added to C15. Narration kept.
5. GSAP 3.15.0 is vendored at `assets/vendor/gsap.min.js` (no CDN at render) and listed in CREDITS, YOUTUBE and the licence table above.
6. Description length corrected to about 4,900 characters (4,939 including line breaks, under the 5,000 limit).
