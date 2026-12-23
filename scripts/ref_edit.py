#!/usr/bin/env python3
"""Editing device measurements (style study only): transition classes at cuts, camera moves inside shots, overlays.
Needs opencv-python-headless (pip install in the venv). Output: an4/<id>/edit.json"""
import sys, os, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from ref_deepstudy import OUT, REFS, FF, ids, probe
W, H = 640, 360

def decode(i):
    p = subprocess.run([FF, '-v', 'error', '-i', f'{REFS}/{i}.mp4', '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8); return a[:a.size // (W * H) * W * H].reshape(-1, H, W)

def sharp(f):
    return float(cv2.Laplacian(f, cv2.CV_32F).var())

def classify(v, k, fps):
    """k = first frame of the new shot. Look at +-4 frames."""
    lo, hi = max(0, k - 4), min(len(v), k + 5)
    luma = np.array([v[j].mean() for j in range(lo, hi)])
    sh = np.array([sharp(v[j]) for j in range(lo, hi)])
    pre, post = np.median(luma[:3]), np.median(luma[-3:])
    ref_sh = max(1.0, min(np.median(sh[:2]), np.median(sh[-2:])))
    d = [np.abs(v[j].astype(np.int16) - v[j - 1]).mean() for j in range(max(1, k - 3), min(len(v), k + 4))]
    if luma.max() > 1.3 * max(pre, post) + 8 or luma.min() < 0.55 * min(pre, post) - 5:
        return 'flash_or_dip'
    if sh.min() < 0.35 * ref_sh:
        return 'blur_whip_zoom'
    if sum(1 for x in d if x > 6) >= 4:
        return 'dissolve_or_morph'
    return 'hard'

def move(v, a, b, fps):
    """first/last frame of shot -> similarity transform via ORB matches"""
    orb = cv2.ORB_create(1200)
    k1, d1 = orb.detectAndCompute(v[a], None); k2, d2 = orb.detectAndCompute(v[b], None)
    if d1 is None or d2 is None or len(k1) < 25 or len(k2) < 25: return None
    ms = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    if len(ms) < 25: return None
    p1 = np.float32([k1[m.queryIdx].pt for m in ms]); p2 = np.float32([k2[m.trainIdx].pt for m in ms])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None or inl.sum() < 18: return None
    s = float(np.hypot(M[0, 0], M[1, 0])); dt = (b - a) / fps
    return dict(scale_per_s=round(s ** (1 / dt), 4), tx_pct_per_s=round(float(M[0, 2] / W * 100 / dt), 2), ty_pct_per_s=round(float(M[1, 2] / H * 100 / dt), 2), inliers=int(inl.sum()), dur=round(dt, 2))

def run(i):
    m = probe(i); fps = m['fps']; c = json.load(open(f'{OUT}/{i}/cuts.json')); v = decode(i)
    cuts = c['cut_frames']; n = len(v)
    cls = {}
    for k in cuts:
        t = classify(v, k, fps); cls[t] = cls.get(t, 0) + 1
    bounds = [0] + cuts + [n]
    mv = []
    for j in range(len(bounds) - 1):
        a, b = bounds[j] + 2, bounds[j + 1] - 3
        if (b - a) / fps < 0.7: continue
        r = move(v, a, b, fps)
        if r: r['t'] = round(a / fps, 2); mv.append(r)
    zoomin = [r for r in mv if r['scale_per_s'] > 1.012]; zoomout = [r for r in mv if r['scale_per_s'] < 0.988]
    pan = [r for r in mv if abs(r['tx_pct_per_s']) > 1.5 or abs(r['ty_pct_per_s']) > 1.5]
    # overlays: flicker (global luma std of diff-free frames), grain = median temporal noise in flat blocks
    idx = np.linspace(2, n - 3, min(120, n - 4)).astype(int)
    noise = []
    for j in idx:
        a = v[j].astype(np.float32); b = v[j + 1].astype(np.float32)
        bl = np.abs(a - b).reshape(H // 20, 20, W // 20, 20).mean((1, 3))
        noise.append(np.percentile(bl, 20))
    lum = np.array([f.mean() for f in v])
    spikes = int(((lum[1:-1] > lum[:-2] + 25) & (lum[1:-1] > lum[2:] + 25)).sum())
    out = dict(id=i, transitions=cls, shots_measured_for_move=len(mv), zoom_in=len(zoomin), zoom_out=len(zoomout), pan=len(pan),
               static=len(mv) - len(set(map(id, zoomin + zoomout + pan))),
               median_zoom_in_scale_per_s=round(float(np.median([r['scale_per_s'] for r in zoomin])), 4) if zoomin else None,
               median_zoom_out_scale_per_s=round(float(np.median([r['scale_per_s'] for r in zoomout])), 4) if zoomout else None,
               grain_floor_p20_temporal_diff=round(float(np.median(noise)), 2), single_frame_luma_spikes=spikes, moves=mv[:60])
    json.dump(out, open(f'{OUT}/{i}/edit.json', 'w'))
    print(i, {k: v_ for k, v_ in out.items() if k != 'moves'})
if __name__ == '__main__':
    for i in (sys.argv[1:] or ids()): run(i)
