#!/usr/bin/env python3
"""Objective measurements on the 11 references (style study only).
Reads an4/<id>/{cuts.json,transcript.json,a.wav}; writes analysis/ref_measure_v4.json.
Measures: caption-change events (full-res bbox, size, position, active frames), offset vs Whisper word onset,
cut vs word onset/gap (J/L proxy), cut vs audio onset, letterbox, vignette, saturation, grain proxy, flashes, freezes."""
import sys, os, json, subprocess, glob, wave
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from ref_deepstudy import OUT, REFS, FF, ids, probe

def words_of(i):
    t = json.load(open(f'{OUT}/{i}/transcript.json'))
    ws = t if isinstance(t, list) else t.get('words') or t.get('segments') or []
    out = []
    for w in ws:
        if 'start' in w:
            out.append((float(w['start']), float(w['end']), w.get('text', w.get('word', ''))))
    return out

def onset_env(i):
    w = wave.open(f'{OUT}/{i}/a.wav'); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 160  # 10 ms
    n = len(x) // hop
    fr = x[:n * hop].reshape(n, hop)
    win = 512
    spec = []
    for k in range(0, len(x) - win, hop):
        spec.append(np.abs(np.fft.rfft(x[k:k + win] * np.hanning(win))))
    spec = np.log1p(30 * np.array(spec))
    flux = np.maximum(0, np.diff(spec, axis=0)).sum(1)
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    rms = np.sqrt((fr ** 2).mean(1))
    return flux, rms

def grab(i, t0, dur, m, gray=True):
    p = subprocess.run([FF, '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', f'{REFS}/{i}.mp4',
        '-vf', f'fps={m["fps"]}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8)
    n = a.size // (m['w'] * m['h'])
    return a[:n * m['w'] * m['h']].reshape(n, m['h'], m['w']).astype(np.float32)

def measure_events(i, c, m, maxn=30):
    ev = [e for e in c['cap_events'] if (e['bbox'][3] - e['bbox'][1]) < 0.22 * 180 and (e['bbox'][2] - e['bbox'][0]) < 0.8 * 320 and e['n'] <= 6]
    if len(ev) > maxn:
        ev = [ev[j] for j in np.linspace(0, len(ev) - 1, maxn).astype(int)]
    sx, sy = m['w'] / 320, m['h'] / 180
    res = []
    for e in ev:
        t = e['t']
        t0 = max(0, t - 3.5 / m['fps'])
        fr = grab(i, t0, 16 / m['fps'], m)
        if len(fr) < 10:
            continue
        x0, y0, x1, y1 = e['bbox']
        X0, Y0, X1, Y1 = int(max(0, (x0 - 3) * sx)), int(max(0, (y0 - 3) * sy)), int(min(m['w'], (x1 + 4) * sx)), int(min(m['h'], (y1 + 4) * sy))
        roi = fr[:, Y0:Y1, X0:X1]
        d = np.abs(np.diff(roi, axis=0)).mean((1, 2))
        base = np.median(d) + 0.3
        active = int((d > 2.5 * base).sum())
        # tight bbox of strong change between first and last frame of window
        dd = np.abs(roi[-1] - roi[0]) > 50
        if dd.sum() < 20:
            continue
        ys, xs = np.where(dd)
        res.append(dict(t=t, bbox_px=[int(X0 + xs.min()), int(Y0 + ys.min()), int(X0 + xs.max()), int(Y0 + ys.max())],
                        active_frames=active, peak_over_base=round(float(d.max() / base), 1)))
    return res

def nearest(a, v):
    return a[np.abs(a - v).argmin()]

def main(i):
    c = json.load(open(f'{OUT}/{i}/cuts.json')); m = probe(i)
    ws = words_of(i)
    on = np.array([w[0] for w in ws]); off = np.array([w[1] for w in ws])
    flux, rms = onset_env(i)
    # audio onset peaks
    pk = [k for k in range(2, len(flux) - 2) if flux[k] > 2.0 and flux[k] == flux[k - 2:k + 3].max()]
    pk_t = np.array(pk) * 0.01
    cuts = np.array(c['cut_times'])
    fp = 1 / m['fps']
    out = dict(id=i, **{k: c[k] for k in ['w', 'h', 'fps', 'dur', 'n_cuts', 'cuts_per_min', 'asl', 'median_shot', 'min_shot', 'max_shot']})
    out['words'] = len(ws); out['speech_start'] = round(float(on.min()), 2) if len(on) else None
    out['words_per_sec'] = round(len(ws) / max(0.1, (off.max() - on.min())), 2) if len(on) else 0
    # cut vs word onset
    if len(cuts) and len(on):
        dco = np.array([cuts_ - nearest(on, cuts_) for cuts_ in cuts])
        out['cuts_within_3f_of_word_onset'] = int((np.abs(dco) <= 3 * fp).sum())
        inword = [(((on <= t) & (off > t + 0.04)).any()) for t in cuts]
        gap = [((on > t - 0.0) & (on - t < 0.25)).any() or (((off < t) & (t - off < 0.25)).any()) for t in cuts]
        out['cuts_inside_word'] = int(sum(inword))
        out['cuts_in_pause'] = int(sum(1 for t in cuts if not ((on <= t) & (off >= t)).any()))
        # sentence gaps >0.3s
        gaps = [(off[k], on[k + 1]) for k in range(len(ws) - 1) if on[k + 1] - off[k] > 0.3]
        out['n_pauses_gt300ms'] = len(gaps)
        out['cuts_in_pause_gt300ms'] = int(sum(1 for t in cuts if any(a <= t <= b for a, b in gaps)))
        # picture cut vs speech: random baseline
        rng = np.random.default_rng(1)
        rnd = rng.uniform(0, c['nframes'] * fp, 2000)
        out['baseline_within_3f_pct'] = round(float(np.mean([abs(r - nearest(on, r)) <= 3 * fp for r in rnd]) * 100), 1)
        out['cuts_within_3f_pct'] = round(out['cuts_within_3f_of_word_onset'] / len(cuts) * 100, 1)
        out['median_cut_minus_word_onset_ms'] = round(float(np.median(dco)) * 1000)
    if len(cuts) and len(pk_t):
        dm = np.array([abs(t - nearest(pk_t, t)) for t in cuts])
        rng = np.random.default_rng(2)
        rnd = rng.uniform(0, c['nframes'] * fp, 2000)
        out['audio_onset_peaks'] = len(pk_t)
        out['cuts_within_3f_of_audio_onset_pct'] = round(float((dm <= 3 * fp).mean() * 100), 1)
        out['baseline_audio_onset_pct'] = round(float(np.mean([abs(r - nearest(pk_t, r)) <= 3 * fp for r in rnd]) * 100), 1)
    # events
    evs = measure_events(i, c, m)
    out['caption_events_measured'] = evs
    if evs:
        bw = [(e['bbox_px'][2] - e['bbox_px'][0]) / m['w'] * 100 for e in evs]
        bh = [(e['bbox_px'][3] - e['bbox_px'][1]) / m['h'] * 100 for e in evs]
        cx = [(e['bbox_px'][2] + e['bbox_px'][0]) / 2 / m['w'] * 100 for e in evs]
        cy = [(e['bbox_px'][3] + e['bbox_px'][1]) / 2 / m['h'] * 100 for e in evs]
        out['event_summary'] = dict(n=len(evs), median_w_pct=round(float(np.median(bw)), 1), median_h_pct=round(float(np.median(bh)), 1),
            median_cx_pct=round(float(np.median(cx)), 1), median_cy_pct=round(float(np.median(cy)), 1),
            median_active_frames=float(np.median([e['active_frames'] for e in evs])))
        if len(on):
            offs = [(e['t'] - nearest(on, e['t'])) * 1000 for e in evs]
            out['event_summary']['caption_change_minus_word_onset_ms_median'] = round(float(np.median(offs)))
            out['event_summary']['within_100ms_pct'] = round(float((np.abs(offs) <= 100).mean() * 100), 1)
    out['all_cap_event_count'] = len(c['cap_events'])
    out['caption_changes_per_sec'] = round(len(c['cap_events']) / m['dur'], 2)
    # global look: 1 fps sample frames
    p = subprocess.run([FF, '-v', 'error', '-i', f'{REFS}/{i}.mp4', '-vf', 'fps=2,scale=320:180:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); a = a[:a.size // (320 * 180 * 3) * 320 * 180 * 3].reshape(-1, 180, 320, 3).astype(np.float32)
    y = a.mean(3)
    rows = y.mean((0, 2))
    bar = int((rows < 6).argmin()) if (rows < 6).any() else 0
    bar_bot = int((rows[::-1] < 6).argmin()) if (rows < 6).any() else 0
    out['letterbox_top_pct'] = round(bar / 180 * 100, 1); out['letterbox_bottom_pct'] = round(bar_bot / 180 * 100, 1)
    cen = y[:, 60:120, 100:220].mean(); cor = np.mean([y[:, :30, :50].mean(), y[:, :30, -50:].mean(), y[:, -30:, :50].mean(), y[:, -30:, -50:].mean()])
    out['vignette_corner_over_center'] = round(float(cor / (cen + 1e-6)), 2)
    mx = a.max(3); mn = a.min(3); sat = ((mx - mn) / (mx + 1)).mean()
    out['mean_saturation'] = round(float(sat), 3); out['mean_luma'] = round(float(y.mean()), 1)
    out['pct_frames_near_grayscale'] = round(float((((mx - mn).mean((1, 2))) < 6).mean() * 100), 1)
    # flashes & freezes from per-frame diff
    ld = np.array(c['luma_diff'])
    out['frozen_runs_ge8_frames'] = int(sum(1 for k, g in __import__('itertools').groupby(ld < 0.05) if k and len(list(g)) >= 8))
    json.dump(out, open(f'{OUT}/{i}/measure.json', 'w'))
    print(i, 'cuts%', out.get('cuts_within_3f_pct'), 'base', out.get('baseline_within_3f_pct'), 'audio%', out.get('cuts_within_3f_of_audio_onset_pct'), out.get('baseline_audio_onset_pct'), 'ev', out.get('event_summary'))

if __name__ == '__main__':
    for i in (sys.argv[1:] or ids()):
        main(i)
