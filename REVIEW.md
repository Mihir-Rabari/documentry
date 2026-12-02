# REVIEW: fact-check and QA (skeleton, to be finished in FEAT-004)

Facts current as of 2026-12-02. Claim IDs and sources are in `script/FACTS.md` and `script/SOURCES.md`.

## On-screen claim to source

Every number, date or label that appears on screen or is spoken. Fill the "Checked" column with the date and a note after re-opening the URL.

| Beat | On-screen or spoken claim | Claim ID | Source URL (see FACTS.md) | Checked |
|---|---|---|---|---|
| 1 | $6.3 BILLION, BINANCE, 29 OCTOBER 2026 | C01 | TRM, Elliptic | 2026-12-02 TRM page reopened, figure 6.36 matches |
| 1 | 20:05 UTC first transfers, ~20:25 UTC most funds gone, "about twenty minutes" | C03, C04 | TRM, WIRED, NPR | 2026-12-02 TRM wording reopened and matches |
| 3 | Ten blockchains, one attacker | C06 | TRM (Elliptic says 11) | |
| 3 | Ledger times (XRP 20:05, Solana 20:10, Bitcoin 20:20, Tron ~20:22, Ethereum ~20:24, Avalanche and Polygon 23:05) | C07 | TRM, Elliptic | |
| 3 | EIP-7702, 50 authorizations, hot wallet | C08, C09 | TRM, Elliptic | |
| 3 | SUSPENDED, Binance suspended withdrawals | C10 | TRM, CNBC | |
| 4 | Report published 3 Nov; June, September, 20 October, 29 October | C11 to C15 | Fortune, NBC, Guardian, BleepingComputer, CNBC | |
| 4 | "This should not have happened" | C16 | Guardian, NBC, Fortune | |
| 4 | Reconstruction rows (Engineer A, B, C, deploy token) | C17 | Fortune | |
| 5 | 36 hours of preparation, mixing service, rehearsal | C18 | TRM, Elliptic | |
| 5 | About $2.7 billion frozen, four issuers named | C19 | TRM | |
| 5 | Sold at more than a 10% discount for ether | C20 | TRM, Elliptic | |
| 5 | Timeline rule (29 Oct, 31 Oct, 3 Nov, 23 Nov) | C22 | Bleeping, TRM, Bitcoin Magazine | |
| 5 | DOJ forfeiture, more than $1.1 billion USDC, more than $2.9 billion | C23 | Bitcoin Magazine, Insurance Business | |
| 6 | About 90% backed, SAFU and insurance fund | C25 | CNBC, AP/PBS | |
| 6 | $4.65B out, $1.01B in, $3.64B net, 06:00 to 15:30 GMT | C27, C28 | BBC (Binance post) | 2026-12-02 BBC reopened, figures match |
| 6 | Just over 2% of $171 billion | C29 | BBC | 2026-12-02 BBC reopened, wording matches |
| 6 | 12 Nov covered $6.34B; 26 Nov suspension lifted | C30, C31 | Bitcoin Magazine, Yahoo | |
| 6 | New CFO nine days after the attack, planned over six months | C32 | Fox Business | |
| 7 | FBI, 31 Oct, North Korea, TraderTraitor, 628 addresses | C33 | Bleeping, AP/PBS, Nextgov | 2026-12-02 Bleeping reopened, FBI quote matches |
| 7 | North Korea denies; "absurd rhetoric", 3 Nov | C35 | Guardian, BBC | 2026-12-02 Guardian reopened, quote matches |
| 7 | Co-CEO did not himself name North Korea | C36 | CNBC | |
| 7 | Report is initial, independent expert reviewing | C37 | NBC, CNBC | |
| 7 | $2.85 billion frozen or intercepted as of 3 Nov | C34 | Guardian, Bleeping, Elliptic | |
| 8 | Reuters 6 Nov insurers, no policy covers it, state-backed exclusions | C39, C40 | Reuters (via syndicated copy) | |
| 8 | "Authenticated does not mean authorized" | C41 | Insurance Business | |
| 8 | Privileged access (HackerNoon, opinion) | C43 | HackerNoon | |
| 9 | No evidence of a private key leak (first statement); Elliptic on signing | C44, C45 | Elliptic | |
| 9 | Plan began in June by Binance's account | C46 | Guardian, CNBC | |

## Wording audit (to run in FEAT-004)

- [ ] No sentence names an individual as responsible. Only organisations and a state that denies the claim.
- [ ] Every attribution verb is present in the narration: "says", "said", "according to", "reported".
- [ ] "Frozen", "covered" and "recovered" are used correctly: covered means Binance replaced tokens from its own funds.
- [ ] No em dashes in any shipped text.

## Technical QA (FEAT-004)

- [ ] lint, check, snapshot contact sheet for every shot
- [ ] render, concat, mux, ffprobe, ebur128 loudness (-15 LUFS), md5
- [ ] motion_metric.py --thr 0.3
