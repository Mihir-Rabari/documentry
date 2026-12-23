#!/usr/bin/env python3
"""Re-open every source URL the film relies on and check that the key phrases are still on the page.
Writes script/_research/verify/<n>.txt (git-ignored) and prints one line per source: status, phrases found.
usage: python3 scripts/verify_sources.py [--only KEY]
sec.gov needs a contact User-Agent.
Text comparison is case-insensitive, ignores punctuation differences in quotes and dashes, and collapses whitespace."""
import html, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "script/_research/verify"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

# key, claim ids, url, phrases that must appear
SOURCES = [
    ("fb_news", "C01 C02 C03 C10", "https://about.fb.com/news/2012/04/facebook-to-acquire-instagram/",
     ["approximately $1 billion", "cash and shares of facebook", "april 9, 2012", "first time we've ever acquired a product and company with so many users",
      "we don't plan on doing many more of these, if any at all"]),
    ("nyt", "C02 C06 C07", "https://archive.nytimes.com/dealbook.nytimes.com/2012/04/09/facebook-buys-instagram-for-1-billion/",
     ["about $1 billion in cash and stock", "some 30 million users", "less than $100 million", "founded two years ago"]),
    ("tc_deal", "C05 C08", "https://techcrunch.com/2012/04/09/facebook-to-acquire-instagram-for-1-billion/",
     ["$500 million valuation", "kevin systrom", "mike krieger"]),
    ("bi", "C04", "http://www.businessinsider.com/instagram-employees-and-investors-2012-4", ["13 lucky employees"]),
    ("wiki", "C12 C13 C14 C15 C16", "https://en.wikipedia.org/w/index.php?title=Instagram&action=raw",
     ["burbn", "mike krieger", "too similar to", "photo-sharing", "$500,000", "1{{nbsp}}million registered users in two months", "10 million in a year",
      "$50 million", "october 6, 2010", "valued instagram at around $20 million"]),
    ("sec10k", "C09", "https://www.sec.gov/Archives/edgar/data/1326801/000132680113000003/fb-12312012x10k.htm",
     ["total purchase price of $521 million", "$300 million in cash", "$194 million", "share-based compensation expense", "fair value of our common stock on the closing date"]),
    ("whatsapp", "C17", "https://about.fb.com/news/2014/02/facebook-to-acquire-whatsapp/", ["february 19, 2014", "approximately $16 billion"]),
    ("tc_1b", "C18", "https://techcrunch.com/2018/06/20/instagram-1-billion-users/", ["1 billion monthly active users", "june 20, 2018"]),
]
# SEC requires a real contact in the User-Agent: export SEC_CONTACT="Your Name you@yourdomain.tld"
SEC_UA = os.environ.get("SEC_CONTACT", "")


def norm(s):
    s = html.unescape(s)
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u2013", "-").replace("\u00a0", " ")
    s = re.sub("[\u200b\u200c\u200d\u2060\ufeff]", "", s)
    return re.sub(r"\s+", " ", s).lower()


def fetch(url):
    r = subprocess.run(["curl", "-sL", "--compressed", "-m", "40", "-A", SEC_UA if "sec.gov" in url else UA, "-w", "\n%{http_code}", url], capture_output=True)
    body = r.stdout.decode("utf-8", "replace")
    body, _, code = body.rpartition("\n")
    return code.strip(), body


def main():
    if not SEC_UA:
        print("NOTE SEC_CONTACT is not set: sec.gov sources are SKIPPED (not verified). Set SEC_CONTACT to a real name and email to check them.")
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0
    for key, ids, url, phrases in SOURCES:
        if only and key != only:
            continue
        if "sec.gov" in url and not SEC_UA:
            print(f"SKIP {key:13s} sec.gov needs SEC_CONTACT {ids}")
            continue
        code, body = fetch(url)
        text = norm(body)
        (OUT / f"{key}.txt").write_text(text)
        miss = [p for p in phrases if p.lower() not in text]
        ok = code == "200" and not miss
        bad += not ok
        print(f"{'OK  ' if ok else 'MISS'} {key:13s} http {code} {len(phrases) - len(miss)}/{len(phrases)} {ids}" + (f"  missing: {miss}" if miss else ""), flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
