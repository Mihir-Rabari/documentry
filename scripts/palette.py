#!/usr/bin/env python3
"""The one palette (analysis/STYLE_ANALYSIS_V2.md DESIGN SPEC). Every colour in generated HTML/CSS comes from here."""
INK = "#14110F"        # shadows, cards, scrims
PAPER = "#F1ECE2"      # caption text, light cards
BRASS = "#E0B15A"      # the single accent: keyword, rules, highlight bar
STONE = "#B9B2A5"      # secondary text
OXIDE = "#B5533C"      # rare warning accent (the twist beat only)
PARCHMENT = "#E9E2D3"  # document plates

SCRIM_ALPHA = 0.80     # caption scrim, validated by scripts/contrast_check.py


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgba(h, a):
    r, g, b = rgb(h)
    return "rgba(%d,%d,%d,%s)" % (r, g, b, ("%.3f" % a).rstrip("0").rstrip("."))


# Fonts bundled in assets/fonts (SIL OFL 1.1, licences next to the files).
FONT_FACE = """@font-face{font-family:'Poppins';font-weight:600;src:url('assets/fonts/Poppins-SemiBold.ttf')}
@font-face{font-family:'Poppins';font-weight:500;src:url('assets/fonts/Poppins-Medium.ttf')}
@font-face{font-family:'Inter';font-weight:100 900;src:url('assets/fonts/Inter-Variable.ttf')}
@font-face{font-family:'Playfair Display';font-weight:400 900;src:url('assets/fonts/PlayfairDisplay-Variable.ttf')}"""
