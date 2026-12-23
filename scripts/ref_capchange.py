#!/usr/bin/env python3
"""Native-fps caption change timeline inside a fixed ROI (white text, or dark with pol='dark').
Usage: ref_capchange.py <id> <x0> <y0> <x1> <y1> [white|dark]. Prints change times, whether each coincides with a picture cut (+-1 frame)
and offset to the nearest Whisper word onset (ms). Writes an4/<id>/capchange.json."""
import sys, os, json, subprocess
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__))
from ref_deepstudy import OUT, REFS, FF, probe

def run(i, box, pol='white'):
    m = probe(i); fps = m['fps']; x0, y0, x1, y1 = box
    p = subprocess.run([FF, '-v', 'error', '-i', f'{REFS}/{i}.mp4', '-vf', f'crop={x1-x0}:{y1-y0}:{x0}:{y0},format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); w, h = x1 - x0, y1 - y0
    a = a[:a.size // (w * h) * w * h].reshape(-1, h, w).astype(np.float32)
    ms = []
    for f in a:
        loc = ndi.uniform_filter(f, 21)
        mk = ((f >= 225) & (f - loc >= 45)) if pol == 'white' else ((f <= 40) & (loc - f >= 45))
        ms.append(ndi.binary_dilation(mk, iterations=2))
    cnt = np.array([x.sum() for x in ms])
    ch = []
    for k in range(1, len(ms)):
        a_, b_ = ms[k - 1], ms[k]
        u = (a_ | b_).sum()
        if u < 40: continue
        j = (a_ & b_).sum() / u
        if j < 0.35: ch.append(k)
    # merge consecutive
    ev = []
    for k in ch:
        if ev and k - ev[-1] <= 2: continue
        ev.append(k)
    c = json.load(open(f'{OUT}/{i}/cuts.json')); cuts = np.array(c['cut_frames'])
    tw = json.load(open(f'{OUT}/{i}/transcript.json')); on = np.array([x['start'] for x in tw])
    rows = []
    for k in ev:
        t = k / fps
        dc = int(np.abs(cuts - k).min()) if len(cuts) else 99
        rows.append(dict(f=k, t=round(t, 3), nearest_cut_frames=dc, word_onset_offset_ms=round(float((t - on[np.abs(on - t).argmin()]) * 1000))))
    res = dict(id=i, roi=box, pol=pol, n_changes=len(ev), on_cut_pct=round(100 * np.mean([r['nearest_cut_frames'] <= 1 for r in rows]), 1) if rows else None,
               within_100ms_of_word_pct=round(100 * np.mean([abs(r['word_onset_offset_ms']) <= 100 for r in rows]), 1) if rows else None,
               median_word_offset_ms=int(np.median([r['word_onset_offset_ms'] for r in rows])) if rows else None, rows=rows,
               text_present_pct=round(float((cnt > 30).mean() * 100), 1))
    json.dump(res, open(f'{OUT}/{i}/capchange.json', 'w'))
    print(i, {k: v for k, v in res.items() if k != 'rows'})
if __name__ == '__main__':
    run(sys.argv[1], [int(v) for v in sys.argv[2:6]], sys.argv[6] if len(sys.argv) > 6 else 'white')
