# SCRIPT: "13 People, 1 Billion Dollars"

Channel: Remy @RemyBriefs. Format: 1920x1080 documentary-style reel, about 90 s (91.7 s as rendered; the earlier 80 s target was dropped when the shot list was slowed to real word timing). Facts checked on 2026-12-03, see `script/FACTS.md` (claim ids [Cnn]). The wording is unchanged from v1 (it was tightened and re-checked against FACTS.md: 13 employees is a secondary-source count, and the close is "when the deal closed", never a date).
Topic assumption (swappable): Instagram sold to Facebook, announced 9 April 2012. To change topic, replace this file and `script/FACTS.md`, then run `scripts/build_assets.py`.

## Rules for reading this file

- Narration lines begin with `VO: `. Only those lines are spoken. Text in `[square brackets]` is never spoken.
- `*word*` marks the key word: it is spoken normally and set in accent in the captions.
- `[pause 0.3s]` adds a gap after the sentence before it. `[lead 0.1s]` at the start of a line adds silence before the beat.
- `[S recipe|key:value|key:value]` starts a shot at the next spoken word; it ends where the next one starts. Recipes are in `scripts/recipes.py`.
- Media ids (V01 to V21 footage, P01 to P30 photos) are in `script/media_manifest.json`. `bg:` puts a graphic over a real clip or photo.
- Recipes: `hero` (bg, ss, lead, key, sty), `linecard` (text, hi, theme: ink/paper/alert), `typed` (bg, text, tag), `blocks` (bg, a, b, tag), `footage` (clip, ss, push, name, role), `photo` (img, dir, fx, fy, name, role), `stat` (bg, num, prefix, suffix, kicker, src, sty: hero, glow, defocus or oblique), `date` (bg, day, month, year, kicker), `doc` (bg, head, hi, tag, src), `quote` (bg, name, text, hi, tag), `bars`, `dots`, `split`, `swap`, `endplate`. `imgs:A,B,C` on a photo marker turns it into a burst: a cut every 4 to 8 frames (frame grid, not word onsets) through those photos, with a tick per cut in the sfx; `hold:1` keeps a shot uncut. `scripts/shots.py` cuts long shots at word onsets (variants of the same media) and plans the transitions.
- Rules: holds of 3 to 8 s only on thesis lines, at least 70% of shots sit on real footage or photos, never more than two graphic-only shots in a row.

## Beat 1: Hook

VO: [lead 0.1s][S dots|n:13|label:EMPLOYEES AT THE SALE]*Thirteen* people. [S stat|bg:V02|sty:glow|num:1|suffix: BILLION|prefix:$|kicker:THE PRICE TAG|fmt:i]One *billion* dollars. [pause 0.2s][S photo|img:P10|dir:in|fx:55]That is what Facebook [S photo|img:P13|dir:l|imgs:P13,P12,P27,P25,P14,P26,P28,P29,P16]paid for Instagram, [S date|bg:P17|day:9|month:APRIL|year:2012|kicker:THE ANNOUNCEMENT]on April ninth, twenty twelve. [pause 0.1s]

## Beat 2: Origin

VO: [lead 0.1s][S footage|clip:V03|ss:1|hold:1]It started as an app called Burbn. A check-in app, [S photo|img:P01|dir:in|fx:50|fy:35|name:Kevin Systrom|role:Co-founder]built by Kevin Systrom [S photo|img:P02|dir:in|fx:50|fy:35|name:Mike Krieger|role:Co-founder]and Mike Krieger. [S linecard|text:It looked too close to Foursquare.|hi:Foursquare|theme:paper]It looked too close to Foursquare. [S footage|clip:V04|ss:3]So they kept one thing, [S photo|img:P14|dir:r]the photos, [S swap|bg:P13|a:BURBN|b:INSTAGRAM]and renamed it *Instagram*. [S footage|clip:V11|ss:4]They had raised just [S stat|bg:V12|sty:hero|num:500000|prefix:$|kicker:SEED MONEY, MARCH 2010|src:Source: Wikipedia, citing TechCrunch|fmt:c]five hundred thousand dollars. [pause 0.1s]

## Beat 3: Rise

VO: [lead 0.1s][S date|bg:V14|day:6|month:OCTOBER|year:2010|kicker:IT LAUNCHED]It launched in October twenty ten. [S stat|bg:V16|sty:hero|num:1|suffix: MILLION|kicker:USERS IN TWO MONTHS|fmt:i]One *million* users in two months. [S stat|bg:P28|sty:glow|num:10|suffix: MILLION|kicker:USERS IN ONE YEAR|fmt:i]Ten million in a year. [S photo|img:P29|dir:l]And the whole company [S dots|n:13|label:EMPLOYEES, APRIL 2012|src:Count per Business Insider]was still *thirteen* people. [pause 0.1s]

## Beat 4: The deal

VO: [lead 0.1s][S hero|bg:V05|ss:2|lead:days before|key:the deal|sty:defocus]Days before the deal, [S bars|series:FEB 2011:20|APR 2012:500|THE DEAL:1000|label:VALUATION, $ MILLIONS|src:Source: TechCrunch]investors valued it at five hundred million. [S stat|bg:P08|sty:oblique|num:2|suffix:X|kicker:IN A FEW DAYS|fmt:i]Then Facebook paid *double*. [S doc|bg:P07|hold:1|ann:circle|head:Facebook buys Instagram for $1 billion|hi:$1 billion|tag:APRIL 9, 2012|src:Recreated headline, our own type]About a billion dollars, in cash and Facebook shares. [S stat|bg:V15|hold:1|sty:hero|num:30|suffix: MILLION|kicker:INSTAGRAM USERS|fmt:i]Instagram had thirty million users. [S photo|img:P11|dir:out]Until then, [S photo|img:P09|dir:l|fx:45|imgs:P09,P06,P30,P08,P04,P10,P05,P07,P01,P11,P02,P12,P03]nearly every Facebook acquisition [S stat|bg:P06|sty:defocus|num:100|prefix:UNDER $|suffix:M|kicker:EARLIER FACEBOOK DEALS|src:Per the New York Times|fmt:i]was under a hundred million. [pause 0.1s]

## Beat 5: The promise

VO: [lead 0.1s][S photo|img:P04|dir:in|fx:60|name:Mark Zuckerberg|role:Facebook CEO, April 2012]Mark Zuckerberg wrote: [S typed|bg:P05|text:we don't plan on doing many more of these,|tag:ZUCKERBERG, APRIL 9, 2012]we don't plan on doing many more of these, [S blocks|bg:P04|a:IF ANY|b:AT ALL.|tag:ZUCKERBERG, APRIL 9, 2012]*if any at all.* [pause 0.1s]

## Beat 6: The twist

VO: [lead 0.1s][S linecard|text:The price moved.|hi:moved|theme:alert]*But* the price moved. [S hero|bg:V18|ss:2|lead:part of the billion was Facebook|key:stock|sty:defocus|hold:1]Part of the billion was Facebook stock, so its value floated. [S photo|img:P18|dir:in]When the deal closed, [S doc|bg:V20|hold:1|ann:marker|head:Total purchase price: $521 million|hi:$521 million|tag:FORM 10-K, 2012|src:Facebook annual report, paraphrased]Facebook's annual report counted [S stat|bg:V07|sty:oblique|num:521|prefix:$|suffix:M|kicker:PRICE AT CLOSING, PER THE 10-K|fmt:i]five hundred twenty-one million dollars, [S stat|bg:V06|hold:1|sty:hero|num:194|prefix:$|suffix:M|kicker:UNVESTED SHARES, COUNTED AS PAY|fmt:i]Separately, one hundred ninety-four million [S photo|img:P03|dir:r|fx:50]in unvested shares [S photo|img:P24|dir:in]for Instagram's staff, counted as pay. [S footage|clip:V12|ss:1]The stock part was valued on closing day. [pause 0.1s]

## Beat 7: Payoff

VO: [lead 0.1s][S date|bg:P15|day:19|month:FEBRUARY|year:2014|kicker:WHATSAPP DEAL ANNOUNCED|hold:1]Two years later, Facebook bought WhatsApp [S stat|bg:V17|sty:defocus|num:16|prefix:$|suffix: BILLION|kicker:ABOUT|fmt:i]for about *sixteen* billion dollars. [S linecard|text:So much for not doing many more.|hi:not doing many more|theme:ink]So much for not doing many more. [S photo|img:P20|dir:l]And Instagram? [S photo|img:P23|dir:r|imgs:P23,P21,P24,P22,P15,P17,P18,P16,P19,P28]By June twenty eighteen, [S stat|bg:V10|sty:glow|ss:3|num:1|suffix: BILLION|kicker:MONTHLY USERS, JUNE 2018|fmt:i]it had one *billion* monthly users. [S split|bg:P21|a:13|b:1B|la:EMPLOYEES AT THE SALE|lb:USERS, SIX YEARS LATER|hold:1]Thirteen people at the sale. One billion users later. [pause 0.2s]

## Beat 8: Close

VO: [lead 0.1s][S footage|clip:V08|ss:1]This is *Remy* Briefs. [S footage|clip:V09|ss:4]Follow for the next one. [S endplate|name:REMY|handle:@RemyBriefs|line:Startup stories, fast]
