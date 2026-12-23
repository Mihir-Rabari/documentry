#!/usr/bin/env python3
"""The one palette (analysis/STYLE_ANALYSIS_V3_PALETTE.md). Every colour in generated HTML/CSS comes from here."""
INK = "#0C1016"        # shadows, cards, scrims
PAPER = "#F4F6F8"      # light cards, secondary text on ink
CAPTION = "#FFFFFF"    # narration captions and display text over footage (measured #FCFCFC to #FFFFFF in the references)
WHITE = "#FFFFFF"      # white title cards (ink text on top)
PALEPAPER = "#C9D3E3"  # typewriter card
NAVY = "#1B2A55"       # typewriter ink
ACCENT = "#5CB6FF"     # the single accent (azure): keyword, rules, highlight bar
STONE = "#A9B3BF"      # secondary text
ALERT = "#8C86FF"      # rare cool violet-blue alert accent (the twist beat only)
ALERT_INK = "#4A43C8"  # alert tag on light cards (5.8:1 on PARCHMENT)
PARCHMENT = "#E3E8EE"  # document plates (cool light card)

SCRIM_ALPHA = 0.86     # peak of the soft bottom gradient under the captions (70% to 90% of the frame height), validated by scripts/contrast_check.py and caption_contrast.py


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
@font-face{font-family:'Playfair Display';font-weight:400 900;src:url('assets/fonts/PlayfairDisplay-Variable.ttf')}
@font-face{font-family:'Playfair Display';font-style:italic;font-weight:400 900;src:url('assets/fonts/PlayfairDisplay-Variable.ttf')}
@font-face{font-family:'Oswald';font-weight:200 700;src:url('assets/fonts/Oswald-Variable.ttf')}
@font-face{font-family:'JetBrains Mono';font-weight:100 800;src:url('assets/fonts/JetBrainsMono-Variable.ttf')}"""
