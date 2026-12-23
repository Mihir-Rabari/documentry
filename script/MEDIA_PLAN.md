# MEDIA PLAN

Topic kept: Instagram sold to Facebook, 9 April 2012. Real footage for the exact event does not exist under a usable license (the 2012 coverage is news-agency material), so b-roll is illustrative and the story is carried by type cards. The pool is large enough (21 clips, 30 photos from about 730 candidates), so no topic change is needed.

Pipeline: `scripts/fetch_media.py search|thumbs|download|proxy`, curated picks in `script/media_picks.json`, result in `script/media_manifest.json`, checked by `scripts/verify_media.py`, credits by `scripts/make_credits.py`. Media lives in `_ref/media/{video,photo,proxy}` and is never committed.

Sources used: Wikimedia Commons (CC BY, CC BY-SA, CC0, public domain, license read from `extmetadata` and the file page), Mixkit (Stock Video Free License only; 7 of 14 first picks were "Restricted, personal use" on their pages and were dropped). Pexels and Pixabay return HTTP 403 to scripts, so they are not used. NASA and Internet Archive were searched; nothing topical was found, so none is used.

Quality limits: Mixkit free clips are 720p, upscaled to the 1080p proxies (use slow push-ins, grade and grain to hide it). Commons clips V08 to V10 and V21 are native 1080p. V06 is only 2.8 s.

## Beat to visual map

Candidates beyond the chosen ones were rejected for being off-topic, low-res or sheet-like (screenshots, logos).

| Beat | Visual needed | Chosen (2+ each) | Backups considered |
|---|---|---|---|
| 1 Hook ($1B, 13 people) | cash close-ups, trading | V01, V02, V12 (bills), V11 (wallet), P17 (Nasdaq studio), P18, P19 (NYSE floor) | banknote photos, money-counting video (Restricted) |
| 2 Origin (Burbn, photo app) | phone in hand, app, founders | V03, V04, V13, P12 and P14 (Instagram on a phone), P13 (icon), P01 (Systrom), P02 and P03 (Krieger) | Systrom 2013 portraits (low-res) |
| 3 Rise (users) | people on phones, taking photos | V14, V16, V17, P25, P26, P27, P28, P29 | CC0 selfie photos |
| 4 The deal | Facebook HQ, money | P06, P07, P11 (aerials), P08, P09 (sign), P10 (campus), V02, V01 | Kerry visit photos (US gov, PD) |
| 5 The promise (Zuckerberg quote) | Zuckerberg, 2012 | P04 (2012), P05, P30 (PD, US State Dept) | F8 2011 slide (rejected: slide) |
| 6 The twist (price moved, 10-K) | desk, code, laptop | V05 (desk with papers), V06, V18, V19, V20, V07 | stock-chart clip (Restricted) |
| 7 Payoff (WhatsApp, 1B users) | messaging apps, SF, phones | P15, P16 (WhatsApp on phone), V10, V09, V08, V21 (SF), V15 | WhatsApp logos (not used) |
| 8 Close | SF skyline | P20 to P24 (SF skyline, night), V10 | Golden Gate clips (Restricted) |

Not found under an allowed license: the Instagram offices, the 2012 announcement, the IPO floor. The one Commons "Facebook on Nasdaq" image is 592 px wide and was rejected. These moments stay as type cards.
