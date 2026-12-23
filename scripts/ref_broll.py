#!/usr/bin/env python3
"""10 evenly spaced sampled narration moments per reference with the spoken words around them (literal vs metaphorical b-roll review). Writes an4/<id>/broll.jpg"""
import sys, os, json, glob
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from ref_deepstudy import OUT, ids
for i in (sys.argv[1:] or ids()):
    w = json.load(open(f'{OUT}/{i}/transcript.json'))
    dur = max(x['end'] for x in w)
    ts = [dur * (k + 0.5) / 10 for k in range(10)]
    ds = sorted(glob.glob(f'{OUT}/{i}/dense/d_*.png'))
    cw, ch = 640, 360
    sh = Image.new('RGB', (cw * 5, (ch + 40) * 2), (20, 20, 20))
    for k, t in enumerate(ts):
        f = ds[min(len(ds) - 1, int(t * 6))]
        im = Image.open(f).convert('RGB').resize((cw, ch))
        x, y = (k % 5) * cw, (k // 5) * (ch + 40)
        sh.paste(im, (x, y))
        txt = ' '.join(a['text'] for a in w if t - 1.2 <= a['start'] <= t + 1.2)
        d = ImageDraw.Draw(sh); d.text((x + 4, y + ch + 4), f't={t:.1f}s', fill=(255, 200, 0)); d.text((x + 4, y + ch + 20), txt[:100], fill=(255, 255, 255))
    sh.save(f'{OUT}/{i}/broll.jpg', quality=88); print(i)
