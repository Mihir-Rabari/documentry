"""Chart series for build_comp.py. Epoch numbers are computed from assets/_raw/dc.csv when present
(re-download: https://epoch.ai/data/data_centers/data_centers.csv), else the committed values from script/SOURCES.md S2.
Every other series follows script/SPEC.md section 6 (endpoints exact, in-between points labelled illustrative)."""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_CSV = ROOT / "assets/_raw/dc.csv"

TOP10 = [("Colossus 2", 1246), ("Anthropic-Amazon New Carlisle", 1037), ("OpenAI Stargate Abilene", 824),
         ("Microsoft Fairwater Atlanta", 636), ("DayOne Nusajaya", 473), ("Meta Prometheus", 471),
         ("DayOne Kempas", 422), ("Microsoft Fairwater Wisconsin", 369), ("Google Pryor (North)", 368), ("Colossus 1", 340)]
COUNTRY = [("United States", 12.94), ("Malaysia", 1.25), ("China", 0.87), ("United Kingdom", 0.09), ("Finland", 0.08)]
if _CSV.exists():
    _r = list(csv.DictReader(open(_CSV, encoding="utf-8")))
    _mw = lambda x: float(x["Current power (MW)"] or 0)
    TOP10 = [(x["Name"], round(_mw(x))) for x in sorted(_r, key=_mw, reverse=True)[:10]]
    _c = {}
    for x in _r:
        _c[x["Country"]] = _c.get(x["Country"], 0) + _mw(x)
    COUNTRY = [(k, round(v / 1000, 2)) for k, v in sorted(_c.items(), key=lambda a: -a[1])[:5]]


def _ease(n, f):
    return [f(i / (n - 1)) for i in range(n)]


# line series: (points as 0..1 normalised y lists, x labels, y labels (min,max), end label, callout, note)
LINES = {
    "chip_capacity": dict(
        y=_ease(11, lambda u: (2.5 ** (u * 2.5) - 1) / (2.5 ** 2.5 - 1)),
        x=["2024", "2025", "2026"], ylab=("0", "AI CHIP CAPACITY ADDED"), end="2.5X A YEAR", call="DOUBLES EVERY 9 MONTHS",
        note="TREND LINE, NOT EXACT QUARTERLY DATA", src="Epoch AI data insight, Oct 29 2026 (CC BY)"),
    "dram_price": dict(
        y=_ease(12, lambda u: u ** 1.6 * 0.88 + 0.12 * u), x=["JAN", "JUN", "DEC 2025"], ylab=("INDEX 100", "272"), end="+172%",
        call="DRAM PRICE INDEX, JAN = 100", note="INDEX DRAWN FROM THE 172% RISE; PATH BETWEEN POINTS ILLUSTRATIVE",
        src="Wikipedia, global memory shortage (cites Reuters, Tom's Hardware)"),
    "dram_price_after": dict(
        y=[0.0, 0.18, 0.4, 0.62, 0.8, 0.92, 1.0, 0.97, 0.9, 0.84, 0.8, 0.77], x=["2025", "MAR 2026", "LATER"], ylab=("INDEX", "PEAK"),
        end="STILL HIGH", call="EASED AFTER TURBOQUANT", note="ILLUSTRATIVE: SOURCE GIVES ONLY THE DIRECTION",
        src="Wikipedia, global memory shortage"),
    "agent_spend": dict(
        y=_ease(13, lambda u: (2 ** (u * 12) - 1) / (2 ** 12 - 1)), x=["12 MONTHS AGO", "6", "NOW"], ylab=("0", "CODING-AGENT USE"),
        end="2X A MONTH", call="DOUBLING ROUGHLY EVERY MONTH", note="EXPONENTIAL FIT, NOT RAW DATA", src="Epoch AI data insight, Oct 5 2026 (CC BY)"),
}

# bar series: list of (label, value), value text format, callout (big, small), source
BARS = {
    "country_gw": dict(rows=[(k, v) for k, v in COUNTRY], unit=" GW", call=("12.9 GW", "UNITED STATES ALONE"), src="Epoch AI, data_centers.csv (CC BY)"),
    "anthropic_spend": dict(rows=[("2023, FULL YEAR", 433), ("Q3 2026, ONE QUARTER", 9863)], unit="", call=("23X", "IN THREE YEARS"), src="Epoch AI data insight, Nov 18 2026 (CC BY)", pre="$", post="M"),
    "broadcom_tpu": dict(rows=[("Q2 2026", 1.0), ("Q3 2026", 2.0)], unit="M", call=("2X", "IN ONE QUARTER"), src="Epoch AI data insight, Nov 4 2026 (CC BY)"),
    "pc_forecast": dict(rows=[("PC MARKET 2026", -10.5)], unit="%", call=("-10%", "TO -11% FORECAST"), src="Gartner and IDC via Wikipedia, global memory shortage"),
    "us_water_gal": dict(rows=[("2023 (DOE 2024)", 17), ("2028 FORECAST", 80)], unit="B GAL", call=("NEARLY 80", "BILLION GALLONS BY 2028"), src="US DOE 2024 report via Wikipedia, AI data center"),
}
