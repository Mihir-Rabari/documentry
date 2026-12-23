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
d.text((70, 120), "13 PEOPLE.", font=f("Poppins-SemiBold.ttf", 118), fill=rgb(PAPER))
d.text((70, 262), "$1 BILLION.", font=f("Poppins-SemiBold.ttf", 118), fill=rgb(ACCENT))
d.rectangle((74, 420, 274, 424), fill=rgb(ACCENT))
d.text((74, 450), "How Instagram was sold to Facebook", font=f("Poppins-Medium.ttf", 40), fill=rgb(PAPER))
d.text((74, 640), "REMY  |  @RemyBriefs", font=f("Poppins-Medium.ttf", 28), fill=rgb(STONE))
im.save(ROOT / "renders" / "thumbnail.jpg", quality=92)
frame.unlink()
