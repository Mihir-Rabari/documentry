#!/usr/bin/env python3
"""Text block detection on full-res 6 fps dense frames (style study only).
Text pixel = extreme luma (>=236 white or <=28 dark) in two consecutive dense frames AND locally contrasting
(differs >=60 from 25px box-mean). Blocks = dilated connected components. Writes an4/<id>/textblocks.json."""
import sys, os, json, glob
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__))
from ref_deepstudy import OUT, ids, probe

def load(f):
    return np.asarray(Image.open(f).convert('L'), np.float32)

def blocks(mask, H, W):
    dil = ndi.binary_dilation(mask, structure=np.ones((5, 19)))
    lab, n = ndi.label(dil)
    out = []
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        ys, xs = sl
        h, w = ys.stop - ys.start, xs.stop - xs.start
        inner = mask[sl] & (lab[sl] == k)
        cnt = int(inner.sum())
        if h < 8 or w < 24 or w / h < 1.3 or cnt < 60 or h > 0.45 * H:
            continue
        # tighten bbox to actual mask pixels
        yy, xx = np.where(inner)
        out.append(dict(x0=int(xs.start + xx.min()), y0=int(ys.start + yy.min()), x1=int(xs.start + xx.max()), y1=int(ys.start + yy.max()), px=cnt))
    return out

def run(i):
    m = probe(i); H, W = m['h'], m['w']
    fs = sorted(glob.glob(f'{OUT}/{i}/dense/d_*.png'))
    res = {'white': [], 'dark': []}
    prev = load(fs[0])
    for k in range(1, len(fs)):
        cur = load(fs[k])
        loc = ndi.uniform_filter(cur, 25)
        for pol in ('white', 'dark'):
            if pol == 'white':
                mk = (cur >= 236) & (prev >= 236) & (cur - loc >= 60)
            else:
                mk = (cur <= 28) & (prev <= 28) & (loc - cur >= 60)
            for b in blocks(mk, H, W):
                b['f'] = k; b['t'] = round(k / 6, 2)
                res[pol].append(b)
        prev = cur
    summ = {}
    for pol, bl in res.items():
        if not bl:
            summ[pol] = dict(n=0); continue
        h = np.array([b['y1'] - b['y0'] + 1 for b in bl]); w = np.array([b['x1'] - b['x0'] + 1 for b in bl])
        cy = np.array([(b['y0'] + b['y1']) / 2 for b in bl]); cx = np.array([(b['x0'] + b['x1']) / 2 for b in bl])
        summ[pol] = dict(n=len(bl), frames=len(set(b['f'] for b in bl)), h_px_p10_50_90=[int(np.percentile(h, q)) for q in (10, 50, 90)],
                         w_px_p50=int(np.median(w)), cy_pct_p10_50_90=[round(float(np.percentile(cy, q) / H * 100), 1) for q in (10, 50, 90)],
                         cx_pct_p50=round(float(np.median(cx) / W * 100), 1),
                         left_margin_px_min=int(min(b['x0'] for b in bl)), right_margin_px_min=int(W - 1 - max(b['x1'] for b in bl)),
                         bottom_margin_px_min=int(H - 1 - max(b['y1'] for b in bl)), top_margin_px_min=int(min(b['y0'] for b in bl)),
                         h_pct_of_frame_p50=round(float(np.median(h) / H * 100), 2))
    json.dump(dict(id=i, w=W, h=H, summary=summ, blocks=res), open(f'{OUT}/{i}/textblocks.json', 'w'))
    print(i, json.dumps(summ))

if __name__ == '__main__':
    for i in (sys.argv[1:] or ids()):
        run(i)
