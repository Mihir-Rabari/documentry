#!/usr/bin/env python3
"""Reference deep study (style study only; nothing from refs is reused).
Stages (run: ref_deepstudy.py <stage> [id ...]):
  cuts    per-frame luma/colour diff at 320x180 -> cuts, caption-region change events -> an4/<id>/cuts.json
  frames  full-res PNG windows around cuts/caption changes + dense 6fps pass -> an4/<id>/{cut,cap,dense}/
  sheets  contact sheets of dense frames
Intermediates live in /projects/sandbox/_ref/an4 (never committed)."""
import sys, os, json, subprocess, glob
import numpy as np
from PIL import Image
REFS = '/projects/sandbox/_ref/refs'
OUT = '/projects/sandbox/_ref/an4'
FF = '/projects/sandbox/_ref/bin/ffmpeg'
FP = '/projects/sandbox/_ref/bin/ffprobe'
W, H = 320, 180

def ids():
    return sorted(os.path.basename(p)[:-4] for p in glob.glob(REFS + '/*.mp4'))

def probe(i):
    o = subprocess.check_output([FP, '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=width,height,r_frame_rate,nb_frames,duration', '-of', 'json', f'{REFS}/{i}.mp4'])
    s = json.loads(o)['streams'][0]
    n, d = s['r_frame_rate'].split('/')
    fps = float(n) / float(d)
    return dict(w=s['width'], h=s['height'], fps=fps, dur=float(s['duration']))

def decode(i, w=W, h=H, gray=False):
    pf = 'gray' if gray else 'rgb24'
    ch = 1 if gray else 3
    p = subprocess.run([FF, '-v', 'error', '-i', f'{REFS}/{i}.mp4', '-vf', f'scale={w}:{h}:flags=area',
        '-f', 'rawvideo', '-pix_fmt', pf, '-'], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    n = a.size // (w * h * ch)
    return a[:n * w * h * ch].reshape(n, h, w, ch).astype(np.float32)

def stage_cuts(i):
    m = probe(i); fps = m['fps']
    v = decode(i)
    y = v.mean(3)
    n = len(y)
    d = np.abs(np.diff(y, axis=0))
    gmean = d.mean((1, 2))
    # histogram distance (robust to motion): 32-bin luma hist L1
    hist = np.stack([np.histogram(f, bins=32, range=(0, 255))[0] / f.size for f in y])
    hd = np.abs(np.diff(hist, axis=0)).sum(1)
    # fraction of pixels changed >24 levels
    frac = (d > 24).mean((1, 2))
    # score: cut when frame diff is far above local median
    med = np.array([np.median(gmean[max(0, k - 8):k + 9]) for k in range(len(gmean))])
    cutmask = (gmean > np.maximum(10, 4 * med + 4)) & (frac > 0.25)
    # also hist jump
    cutmask |= (hd > 0.35) & (gmean > 6)
    cuts = []
    k = 0
    while k < len(cutmask):
        if cutmask[k]:
            cuts.append(k + 1)  # frame index where new shot begins
            k += 3
        else:
            k += 1
    # caption-region change: low global diff but localised bbox change in a band
    ev = []
    for k in range(len(d)):
        if (k + 1) in cuts or any(abs((k + 1) - c) <= 2 for c in cuts):
            continue
        ch = d[k] > 40
        fr = ch.mean()
        if 0.0008 < fr < 0.12 and gmean[k] < 12:
            ys, xs = np.where(ch)
            ev.append(dict(f=k + 1, t=round((k + 1) / fps, 3), frac=round(float(fr), 4),
                           bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    # cluster events within 4 frames
    cl = []
    for e in ev:
        if cl and e['f'] - cl[-1]['f2'] <= 4:
            cl[-1]['f2'] = e['f']
            cl[-1]['n'] += 1
            b = cl[-1]['bbox']; c = e['bbox']
            cl[-1]['bbox'] = [min(b[0], c[0]), min(b[1], c[1]), max(b[2], c[2]), max(b[3], c[3])]
        else:
            cl.append(dict(f=e['f'], f2=e['f'], t=e['t'], n=1, bbox=e['bbox']))
    shot_f = [0] + cuts + [n]
    asl = [(shot_f[j + 1] - shot_f[j]) / fps for j in range(len(shot_f) - 1)]
    res = dict(id=i, **m, nframes=n, cut_frames=cuts, cut_times=[round(c / fps, 3) for c in cuts],
               n_cuts=len(cuts), cuts_per_min=round(len(cuts) / (n / fps) * 60, 2),
               asl=round(float(np.mean(asl)), 3), median_shot=round(float(np.median(asl)), 3),
               min_shot=round(float(min(asl)), 3), max_shot=round(float(max(asl)), 3),
               shot_lengths=[round(a, 3) for a in asl],
               cap_events=cl,
               luma_diff=[round(float(x), 2) for x in gmean], frac=[round(float(x), 4) for x in frac])
    os.makedirs(f'{OUT}/{i}', exist_ok=True)
    json.dump(res, open(f'{OUT}/{i}/cuts.json', 'w'))
    print(i, f'{m["w"]}x{m["h"]}@{fps:.2f}', f'{n} frames', 'cuts', len(cuts), 'ASL', res['asl'], 'capev', len(cl))

def stage_frames(i, dense_fps=6, win=0.4, wfps=20, max_windows=40):
    m = probe(i)
    c = json.load(open(f'{OUT}/{i}/cuts.json'))
    os.makedirs(f'{OUT}/{i}/dense', exist_ok=True)
    subprocess.run([FF, '-v', 'error', '-y', '-i', f'{REFS}/{i}.mp4', '-vf', f'fps={dense_fps}',
        f'{OUT}/{i}/dense/d_%04d.png'], check=True)
    # windows around the first max_windows cuts (spread) full-res at wfps
    cuts = c['cut_times']
    if len(cuts) > max_windows:
        idx = np.linspace(0, len(cuts) - 1, max_windows).astype(int)
        cuts = [cuts[j] for j in idx]
    os.makedirs(f'{OUT}/{i}/cut', exist_ok=True)
    for t in cuts:
        t0 = max(0, t - win)
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{2 * win:.3f}', '-i', f'{REFS}/{i}.mp4',
            '-vf', f'fps={wfps}', '-start_number', '0', f'{OUT}/{i}/cut/c{t:07.3f}_%02d.png'], check=True)
    print(i, 'frames done', len(os.listdir(f'{OUT}/{i}/dense')), 'dense', len(os.listdir(f'{OUT}/{i}/cut')), 'cutwin')

def stage_sheets(i, cols=6, tw=480):
    fs = sorted(glob.glob(f'{OUT}/{i}/dense/d_*.png'))
    m = probe(i)
    th = int(tw * m['h'] / m['w'])
    per = 36
    for s in range(0, len(fs), per):
        chunk = fs[s:s + per]
        rows = (len(chunk) + cols - 1) // cols
        sh = Image.new('RGB', (cols * tw, rows * th))
        for k, f in enumerate(chunk):
            sh.paste(Image.open(f).convert('RGB').resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
        sh.save(f'{OUT}/{i}/sheet_{s // per:02d}.jpg', quality=85)
    print(i, 'sheets', (len(fs) + per - 1) // per)

if __name__ == '__main__':
    st = sys.argv[1]
    for i in (sys.argv[2:] or ids()):
        {'cuts': stage_cuts, 'frames': stage_frames, 'sheets': stage_sheets}[st](i)
