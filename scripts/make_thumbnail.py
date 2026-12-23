#!/usr/bin/env python3
"""renders/thumbnail.jpg (1280x720): a real graded b-roll frame (assets/media/V02.mp4, banknotes) with the title in the
film's palette and fonts. Usage: python3 scripts/make_thumbnail.py"""
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from common import ROOT
from suppress_warm import fix
from palette import INK, PAPER, ACCENT, STONE, rgb

frame = ROOT / "renders" / "_thumb_frame.png"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", str(ROOT / "assets/media/V02.mp4"), "-frames:v", "1",
                "-vf", "scale=1280:720:flags=lanczos", str(frame)], check=True)
im = Image.open(frame).convert("RGB")
# no skin in this frame, so also pull the orange/tan print on the banknote (hue < 26 deg) out of the base frame
im = Image.fromarray(fix(np.asarray(im), -20))
shade = Image.new("RGB", im.size, rgb(INK))
mask = Image.linear_gradient("L").rotate(90).resize(im.size)  # dark on the left, clear on the right
mask = mask.point(lambda v: int(235 - v * 0.62))
im = Image.composite(shade, im, mask)
d = ImageDraw.Draw(im)
f = lambda n, s: ImageFont.truetype(str(ROOT / "assets/fonts" / n), s)
big = f("Oswald-Variable.ttf", 225)
big.set_variation_by_name("Bold")
# same text systems as the film: small lowercase lead (hero keyword, 62/165 ratio), condensed caps hero word with a glow, hard-swap style caption
glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
ImageDraw.Draw(glow).text((86, 250), "$1 BILLION", font=big, fill=(255, 255, 255, 150))
im = Image.alpha_composite(im.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
d = ImageDraw.Draw(im)
d.text((92, 150), "13 people sold it for", font=f("Poppins-Medium.ttf", 74), fill=rgb("#FFFFFF"))
d.text((86, 250), "$1 BILLION", font=big, fill=rgb("#FFFFFF"))
d.rectangle((94, 590, 454, 595), fill=rgb(ACCENT))
d.text((94, 612), "how instagram was sold to facebook", font=f("Poppins-Medium.ttf", 40), fill=rgb(ACCENT))
d.text((94, 668), "remy  |  @RemyBriefs", font=f("Poppins-Medium.ttf", 26), fill=rgb(STONE))
im.save(ROOT / "renders" / "thumbnail.jpg", quality=92)
frame.unlink()
