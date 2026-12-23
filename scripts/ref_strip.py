#!/usr/bin/env python3
"""strip.py <id> <t0> <nframes> [x0 y0 x1 y1] [cols] [step]: montage of consecutive NATIVE-fps frames (optionally cropped) for entry/exit animation study."""
import sys, subprocess, os, io
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from ref_deepstudy import OUT, REFS, FF, probe
i = sys.argv[1]; t0 = float(sys.argv[2]); n = int(sys.argv[3])
m = probe(i)
box = [int(v) for v in sys.argv[4:8]] if len(sys.argv) >= 8 else [0, 0, m['w'], m['h']]
cols = int(sys.argv[8]) if len(sys.argv) > 8 else 4
step = int(sys.argv[9]) if len(sys.argv) > 9 else 1
d = f'{OUT}/strips'; os.makedirs(d, exist_ok=True)
tmp = f'{d}/_{i}'; os.makedirs(tmp, exist_ok=True)
for f in os.listdir(tmp): os.remove(f'{tmp}/{f}')
subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-i', f'{REFS}/{i}.mp4', '-frames:v', str(n * step), '-vf', f'fps={m["fps"]}', f'{tmp}/f_%03d.png'], check=True)
fs = sorted(os.listdir(tmp))[::step]
bw, bh = box[2] - box[0], box[3] - box[1]
cw = min(bw, 3000 // cols); ch = int(cw * bh / bw)
rows = (len(fs) + cols - 1) // cols
sh = Image.new('RGB', (cols * cw, rows * ch))
for k, f in enumerate(fs):
    im = Image.open(f'{tmp}/{f}').convert('RGB').crop(box).resize((cw, ch))
    ImageDraw.Draw(im).text((4, 2), f'#{k * step} t={t0 + k * step / m["fps"]:.2f}', fill=(255, 0, 0))
    sh.paste(im, ((k % cols) * cw, (k // cols) * ch))
out = f'{d}/{i}_{t0:.2f}.png'
sh.save(out); print(out, sh.size)
