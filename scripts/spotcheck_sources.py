#!/usr/bin/env python3
"""Re-fetch source URLs and confirm the cited number appears in the page text.
Usage: python3 scripts/spotcheck_sources.py   (needs network)"""
import re, html, subprocess, datetime

CHECKS = [
    ("S1", "https://red.anthropic.com/2026/mythos-preview/", ["27-year-old", "under $50", "under $20,000"]),
    ("S5", "https://hai.stanford.edu/ai-index/2026-ai-index-report", ["50.1%", "2.7%", "31%", "362"]),
    ("S7", "https://epoch.ai/data-insights/ai-computing-capacity-additions-doubling", ["6,327,416", "827,914", "doubling every 9 months"]),
    ("S10", "https://epoch.ai/data/data-centers", ["15.1 GW", "19.6 GW", "1,037 MW"]),
    ("S11", "https://digitaleconomy.stanford.edu/publications/canaries-in-the-coal-mine/", ["19% below", "ages 22"]),
    ("S13", "https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai", ["27 July 2026", "2 December 2027", "2 August 2028"]),
    ("S16", "https://epoch.ai/data-insights/cyber-incidents-flat-since-fable-5", ["46.2", "44.6"]),
]
for sid, url, needles in CHECKS:
    raw = subprocess.run(["curl", "-sL", "-m", "40", "-A", "Mozilla/5.0", url], capture_output=True, text=True).stdout
    raw = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", "", raw)
    txt = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    txt = re.sub(r"\s+", " ", txt)
    res = {n: (n in txt) for n in needles}
    print(datetime.date.today(), sid, url, res)
