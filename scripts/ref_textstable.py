#!/usr/bin/env python3
"""Keep only text blocks that persist (same bbox +-6px, same polarity) over >=3 consecutive 6 fps frames; summarise per ref."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from ref_deepstudy import OUT, ids

def stable(bl):
    byf = {}
    for b in bl: byf.setdefault(b['f'], []).append(b)
    keep = []
    for b in bl:
        run = 1
        for d in (1, 2, -1, -2):
            if any(abs(c['x0'] - b['x0']) <= 6 * (1 + abs(d)) and abs(c['y0'] - b['y0']) <= 6 and abs(c['y1'] - b['y1']) <= 6 for c in byf.get(b['f'] + d, [])):
                run += 1
        if run >= 3: keep.append(b)
    return keep

def run(i):
    t = json.load(open(f'{OUT}/{i}/textblocks.json')); W, H = t['w'], t['h']
    out = {}
    for pol, bl in t['blocks'].items():
        k = stable(bl)
        if not k: out[pol] = dict(n=0); continue
        h = np.array([b['y1'] - b['y0'] + 1 for b in k]); w = np.array([b['x1'] - b['x0'] + 1 for b in k])
        cy = np.array([(b['y0'] + b['y1']) / 2 / H * 100 for b in k]); cx = np.array([(b['x0'] + b['x1']) / 2 / W * 100 for b in k])
        # position clusters (rounded cy to 5%)
        cl = {}
        for y, x, hh in zip(cy, cx, h): cl.setdefault(round(y / 5) * 5, []).append((x, hh))
        top = sorted(cl.items(), key=lambda kv: -len(kv[1]))[:3]
        out[pol] = dict(n=len(k), frames=len(set(b['f'] for b in k)),
            h_px_p10_50_90=[int(np.percentile(h, q)) for q in (10, 50, 90)], w_px_p50=int(np.median(w)),
            top_row_clusters=[dict(cy_pct=c, n=len(v), cx_pct_med=round(float(np.median([a for a, _ in v])), 1), h_px_med=int(np.median([b for _, b in v]))) for c, v in top],
            margin_px=dict(left=int(min(b['x0'] for b in k)), right=int(W - 1 - max(b['x1'] for b in k)), top=int(min(b['y0'] for b in k)), bottom=int(H - 1 - max(b['y1'] for b in k))))
    json.dump(out, open(f'{OUT}/{i}/textstable.json', 'w'))
    print(i, json.dumps(out))
if __name__ == '__main__':
    for i in (sys.argv[1:] or ids()): run(i)
