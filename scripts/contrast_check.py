#!/usr/bin/env python3
"""WCAG 2.x contrast check for caption/text colors against worst-case backgrounds.
Backgrounds are composited under the caption scrim (rgba ink) as in the design spec."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import CAPTION as PAPER, INK, ACCENT, STONE as MUTED, SCRIM_ALPHA, ALERT_INK, PARCHMENT  # scrim: INK at SCRIM_ALPHA at the gradient peak

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def lin(c): c /= 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def lum(c): r, g, b = map(lin, c); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def cr(a, b): la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
def over(fg, bg, a): return tuple(round(f * a + b * (1 - a)) for f, b in zip(fg, bg))

BACKS = {"pure white (sky/snow/paper scan)": (255, 255, 255), "bright sky #CFE0F0": (207, 224, 240),
         "warm sand #E8D9B5": (232, 217, 181), "mid gray #808080": (128, 128, 128), "black": (0, 0, 0)}
fail = 0
print(f"{'text':8} {'background':34} {'no scrim':>9} {'scrim 80%':>10}")
for tname, t in (("paper", PAPER), ("accent", ACCENT), ("muted", MUTED)):
    for bname, b in BACKS.items():
        raw = cr(rgb(t), b); sc = cr(rgb(t), over(rgb(INK), b, SCRIM_ALPHA))
        need = 4.5 if tname != "muted" else 3.0   # muted = secondary labels only, large text
        ok = sc >= need; fail += not ok
        print(f"{tname:8} {bname:34} {raw:9.2f} {sc:10.2f} {'OK' if ok else 'FAIL (needs >= %.1f)' % need}")
# text on the light document cards (tag, body ink); no scrim, the card is opaque
print()
for tname, t in (("card tag", ALERT_INK), ("card ink", INK)):
    c = cr(rgb(t), rgb(PARCHMENT)); ok = c >= 4.5; fail += not ok
    print(f"{tname:8} on parchment {c:6.2f} {'OK' if ok else 'FAIL (needs >= 4.5)'}")
print("PASS" if not fail else f"{fail} FAIL")
sys.exit(1 if fail else 0)
