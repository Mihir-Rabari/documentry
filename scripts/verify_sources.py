#!/usr/bin/env python3
"""Re-open every source URL the film relies on and check that the key phrases are still on the page.
Writes script/_research/verify/<n>.txt (git-ignored) and prints one line per source: status, phrases found.
usage: python3 scripts/verify_sources.py [--only KEY]
The Guardian returns 403 to curl; it was re-read with a browser-like fetcher (see REVIEW.md).
Text comparison is case-insensitive, ignores punctuation differences in quotes and dashes, and collapses whitespace."""
import html, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "script/_research/verify"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

# key, claim ids, url, phrases that must appear
SOURCES = [
    ("trm1", "C01 C03 C04 C06 C07 C08 C09 C10 C18 C19 C20",
     "https://www.trmlabs.com/resources/blog/north-korea-steals-usd-6-36-billion-from-binance-in-the-largest-hack-in-history",
     ["6.36 billion", "20:05", "ten blockchains", "single attacker", "50 authorizations", "process customer withdrawals",
      "potential security issue", "36 hours", "2.7 billion", "more than 10%"]),
    ("trm2", "C19 C21 C22",
     "https://www.trmlabs.com/resources/blog/binance-hack-update-north-korea-launders-proceeds-through-self-minted-tokens-and-chained-bridges",
     ["2.7 billion", "self-minted", "november 3"]),
    ("elliptic", "C01 C03 C06 C07 C08 C18 C20 C33 C34 C44 C45",
     "https://www.elliptic.co/insights/binance-largest-hack-in-history/",
     ["20:05", "20:24", "tornado cash", "no evidence of a private key leak", "sign transactions on their behalf", "2.85 billion"]),
    ("wired", "C04", "https://www.wired.com/story/the-dollar63-billion-binance-hack-was-pulled-off-in-just-20-minutes/", ["20 minutes"]),
    ("npr", "C04 C05", "https://www.npr.org/2026/10/31/nx-s1-6024426/binance-crypto-heist-cyber-criminals-north-korea", ["20 minutes", "thursday"]),
    ("pbs", "C05 C25 C33", "https://www.pbs.org/newshour/world/fbi-says-north-korea-was-behind-6-3-billion-binance-heist-the-biggest-crypto-hack-in-history",
     ["thursday", "90%", "north korea"]),
    ("cnbc_1029", "C10", "https://www.cnbc.com/2026/10/29/circle-tether-freeze-funds-impacted-by-potential-binance-security-issue.html", ["binance", "withdrawals"]),
    ("cnbc_teng", "C02 C12 C36 C37 C46", "https://www.cnbc.com/2026/11/03/binance-co-ceo-teng-says-hackers-used-fake-job-interviews-to-steal-6point3-billion-in-crypto.html",
     ["june", "ai coding tool", "did not attribute", "independent expert"]),
    ("cnbc_90", "C25 C26 C38", "https://www.cnbc.com/2026/10/31/binance-hack-asset-coverage-withdrawals.html",
     ["90%", "secure asset fund for users", "insurance fund", "treasury", "recovered"]),
    ("guardian", "C11 C13 C14 C16 C34 C35 C46", "https://www.theguardian.com/business/2026/nov/03/hackers-63bn-binance-heist-malware-bogus-job-interviews-cryptocurrency",
     ["this should not have happened", "june", "2.85bn", "absurd rhetoric"]),
    ("fortune", "C12 C13 C14 C17 C24 C42", "https://fortune.com/2026/11/03/binance-hack-details-linkedin/",
     ["project director", "fictitious company", "container deployment permission token", "linkedin"]),
    ("nbc", "C11 C14 C15 C16 C37", "https://www.nbcnews.com/business/markets/binance-hack-fake-job-interview-heist-rcna607238",
     ["initial report", "this should not have happened", "oct. 20"]),
    ("bleep_report", "C08 C13 C15 C34 C42", "https://www.bleepingcomputer.com/news/security/binance-says-fake-job-interview-led-to-63-billion-crypto-heist/",
     ["wallet signing service", "eip-7702", "2.85"]),
    ("bleep_fbi", "C22 C33", "https://www.bleepingcomputer.com/news/security/fbi-links-63-billion-binance-crypto-heist-to-north-korean-hackers/",
     ["tradertraitor", "was responsible for the theft", "628"]),
    ("nextgov", "C33", "https://www.nextgov.com/cybersecurity/2026/10/fbi-involved-response-63-billion-binance-hack-linked-north-korea/416946/", ["north korea", "fbi"]),
    ("bbc_out", "C21 C26 C27 C29", "https://www.bbc.com/news/articles/cwj34gdmnly4o",
     ["4.649 billion", "1.01 billion", "3.64 billion", "just over 2%", "171bn"]),
    ("bbc_nk", "C35", "https://www.bbc.com/news/articles/c6rey4v53exgo", ["absurd rhetoric"]),
    ("fox", "C32", "https://www.foxbusiness.com/fox-news-tech/binance-names-new-cfo-days-cryptocurrency-hack", ["nine days", "six months"]),
    ("btcmag_lift", "C01 C24 C30 C31 C38", "https://bitcoinmagazine.com/news/binance-lifts-withdrawal-suspension-hack",
     ["6.34 billion", "fully lifted", "coverage is not the same as recovery"]),
    ("btcmag_doj", "C22 C23", "https://bitcoinmagazine.com/news/doj-forfeit-usdc-binance-hack", ["1.1 billion", "36 addresses", "2.9 billion"]),
    ("insbiz", "C23 C41", "https://www.insurancebusinessmag.com/us/news/cyber/binance-fallout-exposes-the-insurance-question-behind-a-crypto-theft-598598.aspx",
     ["authenticated doesn't mean authorized", "2.9 billion"]),
    ("gbf_reuters", "C39 C40", "https://www.globalbankingandfinance.com/binance-6-3-billion-heist-prompt-closer-scrutiny-insurers/",
     ["scrutinize", "no available crypto insurance could cover", "state-backed"]),
    ("yahoo", "C30", "https://finance.yahoo.com/markets/crypto/articles/binance-restores-6-3-billion-183425539.html", ["6.3 billion", "november 12"]),
    ("hackernoon", "C43", "https://hackernoon.com/the-$63-billion-binance-hack-exposes-a-deeper-problem-with-privileged-access", ["privileged access"]),
]


def norm(s):
    s = html.unescape(s)
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2010", "-").replace("\u2011", "-").replace("\u2013", "-").replace("\u00a0", " ")
    s = re.sub("[\u200b\u200c\u200d\u2060\ufeff]", "", s)
    return re.sub(r"\s+", " ", s).lower()


def fetch(url):
    r = subprocess.run(["curl", "-sL", "--compressed", "-m", "40", "-A", UA, "-w", "\n%{http_code}", url], capture_output=True)
    body = r.stdout.decode("utf-8", "replace")
    body, _, code = body.rpartition("\n")
    return code.strip(), body


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0
    for key, ids, url, phrases in SOURCES:
        if only and key != only:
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
