#!/usr/bin/env python3
"""Sound design, built from physical models and processed noise (no downloaded stock whooshes, dings or sine risers).

Models used: modal synthesis for wood, rubber, steel and paper-on-desk impacts (damped partials at measured
ratios), Poisson grain clouds of band-passed noise for paper and relay ticks, stick-slip friction for the scrape
and the chair, Karplus-Strong for the low held note, synthetic room impulse responses for convolution reverb,
tape-style soft saturation, reversal and pitch-by-resampling. Every cue is timed to a word in
assets/audio/vo/words.json, so it stays locked to the voice if the VO is re-rendered.

Outputs (assets/audio/stems/, gitignored): sfx.wav (spot cues), room.wav (beds, hum, drones), pulse.wav (heartbeat motif)
and assets/audio/cues.json (cue list + ducking windows used by mix.py), assets/audio/sfx/CUES.md (human readable).
"""
import json
import re
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from common import ROOT, MIX_SR as SR

AUD = ROOT / "assets" / "audio"
STEM = AUD / "stems"
SFXD = AUD / "sfx"
RNG = np.random.default_rng(20261126)


# ---------------------------------------------------------------- DSP helpers
def bp(x, lo, hi, order=3):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=3):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=3):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def tt(d):
    return np.arange(int(d * SR)) / SR


def noise(d, rng=None):
    return (rng or RNG).standard_normal(int(d * SR)).astype(np.float64)


def pink(d, rng=None):
    n = int(d * SR)
    w = (rng or RNG).standard_normal(n)
    f = np.fft.rfft(w)
    k = np.arange(len(f)); k[0] = 1
    return np.fft.irfft(f / np.sqrt(k), n) * 40


def sat(x, drive=2.0):
    return np.tanh(x * drive) / np.tanh(drive)


def mixn(a, b):
    n = max(len(a), len(b))
    y = np.zeros(n)
    y[: len(a)] += a
    y[: len(b)] += b
    return y


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def modal(freqs, decays, amps, d, rng=None, jitter=0.01):
    t = tt(d)
    y = np.zeros_like(t)
    r = rng or RNG
    for f, dc, a in zip(freqs, decays, amps):
        f = f * (1 + r.uniform(-jitter, jitter))
        y += a * np.sin(2 * np.pi * f * t + r.uniform(0, 6.28)) * np.exp(-t * dc)
    return y


def click(d=0.02, lo=1500, hi=6000, rng=None):
    n = noise(d, rng)
    return bp(n, lo, hi) * np.exp(-tt(d) * (6.0 / d))


def pitch(x, semis):
    r = 2 ** (semis / 12)
    from fractions import Fraction
    fr = Fraction(r).limit_denominator(200)
    return resample_poly(x, fr.denominator, fr.numerator)


def ir(d=1.2, lo=200, hi=7000, rt=0.5, rng=None):
    n = noise(d, rng)
    e = np.exp(-tt(d) * (6.9 / rt))
    x = bp(n, lo, hi, 2) * e
    x[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return x / np.sqrt(np.sum(x ** 2))


def reverb(x, wet=0.25, **kw):
    r = ir(**kw)
    y = fftconvolve(x, r)[: len(x) + len(r) // 2]
    out = np.zeros(len(y))
    out[: len(x)] += x * (1 - wet)
    return out + y * wet * (np.max(np.abs(x)) / (np.max(np.abs(y)) + 1e-9))


# ---------------------------------------------------------------- sound models
def woodblock(take=0, f0=900):
    r = np.random.default_rng(100 + take)
    f = f0 * (1 + 0.07 * take)
    y = modal([f, f * 2.4, f * 4.1], [90, 140, 220], [1, .45, .2], 0.18, r)
    c = 0.5 * click(0.012, 800, 5000, r)
    y[: len(c)] += c
    return norm(y, 0.7)


def rubber_stamp(take=0, low=True):
    r = np.random.default_rng(200 + take)
    body = modal([78 + 9 * take, 150 + 15 * take, 310], [26, 38, 60], [1, .5, .2], 0.45, r)
    slap = bp(noise(0.05, r), 300, 3200) * np.exp(-tt(0.05) * 70)
    y = body.copy()
    y[: len(slap)] += slap * 0.9
    y = lp(y, 2200 if low else 4000)
    return norm(reverb(y, 0.12, d=0.6, rt=0.25, rng=r), 0.85)


def key_press(take=0, big=False):
    r = np.random.default_rng(300 + take)
    top = bp(noise(0.03, r), 2200, 6500) * np.exp(-tt(0.03) * 150) * 0.7
    case = modal([310, 640, 1210], [70, 90, 130], [1, .6, .3], 0.12, r)
    y = np.zeros(int(0.15 * SR))
    y[: len(top)] += top
    y[: len(case)] += case
    if big:
        y += 0.6 * modal([120, 240], [40, 60], [1, .4], 0.15, r)[: len(y)]
    return norm(y, 0.7)


def card_slap(take=0):
    r = np.random.default_rng(400 + take)
    n = bp(noise(0.12, r), 900 + 200 * take, 6500) * np.exp(-tt(0.12) * 55)
    body = modal([190 + 20 * take, 410], [60, 90], [1, .4], 0.12, r)
    return norm(n + 0.5 * body, 0.75)


def relay_tick(rng=None, hi=False):
    r = rng or RNG
    f = r.uniform(2300, 3700) if hi else r.uniform(1800, 2900)
    t = tt(0.012)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 700) + click(0.012, 2000, 6500, r)
    return norm(y, 0.5)


def low_click(r=None):
    y = modal([210, 560, 1300], [150, 200, 280], [1, .5, .25], 0.1, r or np.random.default_rng(5))
    return norm(y, 0.7)


def paper(d=0.5, density=900, bright=4500, rng=None, shape=None):
    """Granular paper: Poisson cloud of short band-passed bursts."""
    r = rng or RNG
    n = int(d * SR)
    y = np.zeros(n)
    k = int(density * d)
    pos = r.integers(0, n - 800, k)
    if shape is not None:
        # density follows a shape curve: rejection sampling
        u = r.random(k)
        keep = u < np.interp(pos / n, np.linspace(0, 1, len(shape)), shape)
        pos = pos[keep]
    for p in pos:
        L = int(r.uniform(0.0008, 0.004) * SR)
        g = r.standard_normal(L) * np.hanning(L) * r.uniform(.2, 1.0)
        y[p:p + L] += g
    y = bp(y, 700, bright)
    return norm(y, 0.6)


def paper_slide(d=0.6, take=0):
    r = np.random.default_rng(500 + take)
    y = paper(d, 5000, 6000, r)
    env = np.sin(np.pi * np.linspace(0, 1, len(y))) ** 1.5
    return norm(y * env + 0.2 * bp(noise(d, r), 300, 1200) * env, 0.5)


def paper_tear(take=0, d=0.9):
    r = np.random.default_rng(600 + take)
    shape = np.concatenate([np.linspace(.4, 1, 20), np.linspace(1, .2, 40)])
    y = paper(d, 9000, 8000, r, shape)
    y *= (1 + 0.8 * np.sin(2 * np.pi * (19 + 5 * take) * tt(d)))
    return norm(y, 0.65)


def paper_set_down(take=0):
    r = np.random.default_rng(700 + take)
    thump = modal([95, 180], [30, 50], [1, .4], 0.3, r)
    flut = paper(0.25, 4000, 5000, r, np.linspace(1, .1, 20))
    y = thump * .8
    y[: len(flut)] += flut * .5
    return norm(lp(y, 3000), 0.7)


def paper_flick(take=0):
    r = np.random.default_rng(800 + take)
    y = bp(noise(0.09, r), 1500, 7500) * np.exp(-tt(0.09) * 45) * (1 + .6 * np.sin(2 * np.pi * 70 * tt(0.09)))
    return norm(y, 0.6)


def pencil_tick(take=0):
    r = np.random.default_rng(900 + take)
    y = modal([2100 + 150 * take, 3900], [260, 330], [1, .4], 0.05, r)
    c = 0.6 * click(0.01, 3000, 8000, r)
    y[: len(c)] += c
    return norm(y, 0.45)


def clock_tick(take=0):
    r = np.random.default_rng(1000 + take)
    tick = click(0.006, 3000, 9000, r)
    case = modal([1320, 2790, 4100], [120, 170, 240], [1, .6, .25], 0.08, r)
    y = np.zeros(int(0.5 * SR))
    y[: len(tick)] += tick * .9
    y[: len(case)] += case * .7
    return norm(reverb(y, 0.25, d=0.5, lo=800, hi=9000, rt=.3, rng=r), 0.8)


def chunk_clunk():
    r = np.random.default_rng(1100)
    y = modal([62, 131, 247, 391, 733], [14, 22, 30, 45, 70], [1, .7, .5, .35, .2], 0.9, r, 0.03)
    y[: 300] += bp(noise(300 / SR, r), 400, 3000)[:300] * 1.2
    return norm(reverb(lp(y, 2500), 0.2, d=.8, rt=.4, rng=r), 0.9)


def shelf_knock():
    r = np.random.default_rng(1200)
    y = modal([140, 290, 520, 880], [30, 45, 70, 110], [1, .6, .35, .2], 0.45, r)
    return norm(reverb(lp(y, 2500), .2, d=.7, rt=.35, rng=r), .8)


def sub_thud(d=1.4):
    r = np.random.default_rng(1300)
    t = tt(d)
    f = 48 + 40 * np.exp(-t * 12)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    y += 0.2 * lp(noise(d, r), 160) * np.exp(-t * 8)
    return norm(sat(y, 1.5), 0.9)


def sub_swell(d=0.9):
    """Reversed sub thud: a felt swell that resolves into a thump. Not a riser."""
    x = sub_thud(d + 0.5)[: int(d * SR)]
    y = x[::-1].copy()
    y *= np.linspace(0.2, 1, len(y)) ** 1.5
    return norm(y, 0.85)


def chair_creak():
    r = np.random.default_rng(1400)
    d = 0.9
    t = tt(d)
    f = 420 + 160 * np.sin(2 * np.pi * 1.1 * t) + 90 * t
    stick = (np.sin(2 * np.pi * 23 * t + 4 * np.sin(2 * np.pi * 7 * t)) > 0.2).astype(float)
    y = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(2.02 * f) / SR)) * stick
    y = bp(y + 0.5 * noise(d, r) * stick, 300, 1800) * np.sin(np.pi * t / d) ** 1.5
    return norm(y, 0.45)


def mech_scrape(d=4.0):
    """Metal on metal friction riser: stick-slip excitation into a steel-plate resonator bank, speeding up and brightening."""
    r = np.random.default_rng(1500)
    t = tt(d)
    speed = 0.15 + 0.85 * (t / d) ** 1.8
    ph = np.cumsum(speed * 38) / SR
    stick = (ph % 1.0)
    exc = (stick ** 3 + 0.3 * noise(d, r)) * speed
    y = np.zeros(len(t))
    for f, q in [(311, 40), (697, 55), (1180, 60), (1930, 70), (3100, 80), (4700, 90)]:
        y += bp(exc, f * .93, f * 1.07, 2) * (q / 40)
    y = sat(y / (np.max(np.abs(y)) + 1e-9), 2.5) * (t / d) ** 1.3
    y = reverb(y, 0.2, d=1.0, rt=.5, rng=r)[: len(t)]
    return norm(y, 0.8)


def steel_impact():
    r = np.random.default_rng(1600)
    d = 4.0
    y = modal([46, 93, 187, 311, 497, 810, 1313, 2090], [2.2, 3, 4.5, 6, 8, 11, 16, 24],
              [1, .8, .6, .5, .35, .25, .15, .1], d, r, 0.02)
    y[: int(.02 * SR)] += bp(noise(.02, r), 100, 6000) * 1.5
    y = reverb(sat(y, 1.6), 0.45, d=2.5, lo=80, hi=5000, rt=1.8, rng=r)
    return norm(y[: int(d * SR)], 0.97)


def karplus(f, d=6.0, bright=0.5, rng=None):
    r = rng or np.random.default_rng(1700)
    n = int(SR / f)
    buf = lp(r.standard_normal(n), 1800 * bright + 300)
    out = np.zeros(int(d * SR))
    for i in range(len(out)):
        j = i % n
        nxt = 0.5 * (buf[j] + buf[(j + 1) % n]) * 0.9995
        out[i] = buf[j]
        buf[j] = nxt
    return out


def low_note():
    y = karplus(73.4, 7.0)  # D2
    y += 0.6 * karplus(36.7, 7.0, 0.3, np.random.default_rng(1701))
    y = reverb(lp(y, 900), 0.55, d=3.0, lo=100, hi=3500, rt=2.5)
    y = y[: int(7.5 * SR)]
    y *= np.minimum(1, tt(7.5)[: len(y)] / 0.05)
    return norm(y, 0.8)


def mains_hum(d, f=60.0):
    t = tt(d)
    y = np.zeros(len(t))
    for h, a in [(1, .5), (2, 1.0), (3, .45), (4, .3), (5, .22), (6, .12), (8, .08)]:
        y += a * np.sin(2 * np.pi * f * h * t * (1 + 0.0003 * np.sin(2 * np.pi * .07 * t + h)))
    y *= (1 + 0.15 * np.sin(2 * np.pi * 0.11 * t))
    y += lp(pink(d), 400) * 0.3
    return y


def wind(d, rng=None):
    n = pink(d, rng)
    t = tt(d)
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.08 * t + 1) * np.sin(2 * np.pi * 0.031 * t + 2)
    return bp(n, 120, 900) * gust


def room_tone(d, kind="office", rng=None):
    r = rng or np.random.default_rng(1800)
    p = pink(d, r)
    if kind == "office":     # air handling and a computer fan behind the walls
        y = lp(p, 420) * .8 + bp(pink(d, r), 900, 2400) * .06 + mains_hum(d, 60) * .05
    elif kind == "fab":      # big air handler: broad low rush and a 100 Hz fan blade tone
        y = lp(p, 700) + bp(pink(d, r), 1000, 3000) * .15 + 0.2 * np.sin(2 * np.pi * 103 * tt(d))
    else:
        y = lp(p, 500)
    return y


def drone(d, f0=55.0):
    """Low bowed-like drone: harmonic stack with slow beating partials, through tape saturation and a long room."""
    t = tt(d)
    y = np.zeros(len(t))
    r = np.random.default_rng(1900)
    for h in range(1, 10):
        det = 1 + r.uniform(-0.004, 0.004)
        y += (1 / h ** 1.2) * np.sin(2 * np.pi * f0 * h * det * t + r.uniform(0, 6))
    y += 0.3 * lp(noise(d, r), 300)
    y = sat(y / np.max(np.abs(y)), 1.8)
    return reverb(lp(y, 1400), 0.4, d=2.0, lo=60, hi=3000, rt=1.6, rng=r)[: len(t)]


# ---------------------------------------------------------------- timeline and anchors
class Timeline:
    def __init__(self, total):
        self.n = int((total + 3) * SR)
        self.stems = {k: np.zeros((self.n, 2)) for k in ("sfx", "room", "pulse")}
        self.cues = []
        self.duck = []

    def put(self, stem, x, t, gain_db=0.0, pan=0.0, cue=None, why="", made=""):
        x = np.asarray(x, dtype=np.float64)
        g = 10 ** (gain_db / 20)
        L = np.cos((pan + 1) * np.pi / 4)
        R = np.sin((pan + 1) * np.pi / 4)
        i0 = int(t * SR)
        if i0 < 0:
            x = x[-i0:]
            i0 = 0
        x = x[: self.n - i0]
        self.stems[stem][i0:i0 + len(x), 0] += x * g * L
        self.stems[stem][i0:i0 + len(x), 1] += x * g * R
        if cue:
            self.cues.append(dict(cue=cue, stem=stem, t=round(t, 2), dur=round(len(x) / SR, 2), gain_db=gain_db, why=why, made=made))

    def silence(self, t0, t1, targets, gain_db=-60.0, why=""):
        self.duck.append(dict(t0=round(t0, 2), t1=round(t1, 2), targets=targets, gain_db=gain_db, why=why))


def build():
    words = json.loads((AUD / "vo" / "words.json").read_text())
    tm = json.loads((AUD / "vo" / "vo_timing.json").read_text())
    B = {int(k): v for k, v in tm["beats"].items()}
    total = tm["film_duration"]
    norm_t = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    toks = [norm_t(w["text"]) for w in words]

    def W(phrase, after=0.0, end=False):
        """Start (or end) time of the first occurrence of a phrase after time `after`."""
        p = [norm_t(x) for x in phrase.split()]
        for i in range(len(toks) - len(p) + 1):
            if words[i]["start"] >= after - 1e-6 and toks[i:i + len(p)] == p:
                return words[i + len(p) - 1]["end"] if end else words[i]["start"]
        raise KeyError(f"anchor not found: {phrase!r} after {after}")

    T = Timeline(total)
    F = 1 / 30  # one frame
    title_t = B[1]["end"] + 0.8
    rooms = {}
    # ---- room tones and beds
    rt1 = room_tone(B[1]["end"] + 1.5, "office")
    T.put("room", rt1 * np.minimum(1, tt(len(rt1) / SR) / 1.0)[: len(rt1)], 0, -34, cue="room_office_open", why="cold open, frame 0 to title cut", made="pink noise through 420 Hz low-pass plus 60 Hz mains harmonics (synthetic room tone)")
    t_drone = W("twenty-seven")
    d1 = drone(4.2)
    d1 *= np.hanning(len(d1)) ** 0.5
    T.put("room", d1, t_drone - 0.5, -24, cue="drone_counter", why="counter 1998 to 2026 runs; cuts to silence at the hold", made="harmonic stack on 55 Hz with detuned partials, tape saturation, convolution room")
    # ---- cold open spot cues
    T.put("sfx", key_press(0, big=True), W("added") + F, -12, -0.1, "keyboard_bottom_out", "'added': the line is typed in", "modal plastic case + top-out click")
    for i in range(10):
        T.put("sfx", woodblock(i % 3, 760 + 70 * (i % 4)), W("change") + 0.12 * i, -17, -0.4 + 0.09 * i,
              "wood_block_%02d" % (i + 1) if i in (0, 9) else None, "packet block %d lands" % (i + 1), "modal wood block, 3 rotating takes (blocks 2-9 not listed)")
    T.put("sfx", rubber_stamp(0), W("worked.") + F, -9, -0.2, "stamp_worked", "'worked.' fills the frame", "modal rubber body + paper slap, take 1")
    T.put("sfx", rubber_stamp(1), W("shipped.") + F, -9, 0.2, "stamp_shipped", "'shipped.' fills the frame", "same model, take 2 (lower, longer)")
    T.silence(W("shipped.", end=True) + 0.05, W("shipped.", end=True) + 0.85, ["room"], -14, "0.8 s hold after 'shipped.'")
    T.put("sfx", key_press(1), W("spring,") + F, -14, 0, "key_tick_pulse", "orange rule pulses once", "plastic key model, take 2")
    T.put("sfx", sub_thud(1.2), W("fifty") + F, -8, 0, "stamp_thud_50", "'$50' is stamped across the line", "pitch-dropping sine body with saturated low noise")
    T.put("sfx", rubber_stamp(2, low=True), W("fifty") + F, -13, 0, "stamp_50_slap", "layer of the same stamp", "rubber stamp model, take 3")
    # ---- title card hit (processed from the stamp, long hall)
    th = reverb(lp(mixn(sub_thud(2.0), 0.6 * rubber_stamp(2)), 900), 0.5, d=3.0, lo=80, hi=3000, rt=2.2)
    T.put("sfx", th, title_t + F, -6, 0, "title_hit", "hard cut to the title plate", "stamp thud + rubber stamp, 2.2 s convolution hall")
    # ---- chapter 1
    s3 = B[3]["start"]
    T.put("sfx", paper_slide(0.7, 0), s3 - 0.4, -15, -0.3, "chapter_card_1", "chapter card '1 The Line' slides in", "granular band-passed noise bursts under a half-sine envelope")
    rt = W("pointed")
    ticks = []
    n_t = 150
    for k in range(n_t):
        u = k / n_t
        tk = rt + 3.0 * (1 - (1 - u) ** 1.6)
        ticks.append((tk, 1 - 0.7 * u))
    for k, (tk, a) in enumerate(ticks):
        T.put("sfx", relay_tick(np.random.default_rng(k)), tk, -26 + 6 * a, RNG.uniform(-.7, .7))
    T.cues.append(dict(cue="relay_rain", stem="sfx", t=round(rt, 2), dur=3.0, gain_db=-24, why="1,000 squares light one by one", made="150 relay-style ticks (damped resonance + noise click, random pitch 1.8-3.7 kHz), density thinning"))
    T.put("sfx", low_click(), rt + 3.2, -9, 0, "orange_square_click", "one square turns orange", "damped modal click")
    for i, off in enumerate((0.0, 1.2, 2.4)):
        T.put("sfx", card_slap(i), W("You cannot know") + off, -10, (-.3, 0, .3)[i], f"index_card_slap_{i+1}", "orange square relocates (hard replace)", "noise burst + card-stock body, 3 takes")
    # carriage return: ratchet ticks then a stop
    car = np.zeros(int(0.9 * SR))
    for k in range(22):
        tk = 0.5 * (k / 22) ** 0.8 * 1.0
        c = relay_tick(np.random.default_rng(900 + k), hi=False)
        car[int(tk * SR): int(tk * SR) + len(c)] += c * (0.4 + 0.6 * k / 22)
    stop = modal([250, 640, 1490], [55, 80, 110], [1, .5, .3], 0.2, np.random.default_rng(77))
    car[int(0.55 * SR): int(0.55 * SR) + len(stop)] += stop
    T.put("sfx", norm(car, .8), W("sixteen-year-old") - 0.1, -12, -0.2, "typewriter_carriage", "case file 2 slides in (FFmpeg)", "ratcheting damped ticks decelerating into a modal stop")
    T.put("sfx", key_press(2, big=True), W("server.", end=True) - 0.25, -11, .1, "key_root", "'root' typed at the prompt", "plastic key model, take 3")
    # dot fill: granular ticks rising by semitone, 4 s
    t0 = W("Mozilla")
    steps = 36
    for k in range(steps * 2):
        u = k / (steps * 2)
        sem = int(u * 12)
        T.put("sfx", pitch(pencil_tick(k % 3), sem), t0 + 0.2 + 3.6 * u ** 0.9, -21 + 4 * u, RNG.uniform(-.5, .5))
    T.cues.append(dict(cue="dot_fill_ticks", stem="sfx", t=round(t0 + .2, 2), dur=3.6, gain_db=-20, why="271 dots fill the column", made="pencil-tick model resampled up one octave in semitone steps (72 ticks)"))
    t0 = W("After one month")
    for k in range(90):
        u = k / 90
        T.put("sfx", relay_tick(np.random.default_rng(3000 + k), True), t0 + 0.2 + 1.2 * u ** 1.4, -27 + 7 * u, RNG.uniform(-.8, .8))
    T.cues.append(dict(cue="pixel_wall_rush", stem="sfx", t=round(t0 + .2, 2), dur=1.2, gain_db=-22, why="10,000 pixels fill row by row", made="90 high relay ticks, density building"))
    T.silence(t0 + 1.4, t0 + 1.7, ["music", "room", "pulse"], -40, "0.3 s of nothing when the wall completes")
    # ---- chapter 2
    s4 = B[4]["start"]
    T.put("sfx", paper_flick(0), W("That was April") - 0.05, -14, 0, "paper_turn_calendar", "calendar page April to November", "band-passed noise flick with 70 Hz flutter")
    T.put("sfx", woodblock(0, 640), W("Astra,") + F, -16, -.25, "tap_astra", "GPT-6 Astra tick stamps on", "wood block model, low pitch")
    T.put("sfx", woodblock(2, 1040), W("Mythos models.") + F, -16, .25, "tap_mythos", "Fable and Mythos tick stamps on", "wood block model, higher pitch")
    sx = paper(1.6, 2600, 6500, np.random.default_rng(42), np.linspace(.15, 1, 30) ** 2)
    sx *= np.linspace(.2, 1, len(sx)) ** 1.5
    T.put("sfx", sx, W("went from") - 0.1, -17, 0, "paper_rustle_riser_swe", "SWE-bench bar rises", "granular paper rustle, density and level ramping up, stops dead at the bar top (no tone)")
    t0 = W("climbed from")
    for k in range(12):
        T.put("sfx", pencil_tick(k % 3), t0 + 0.35 + .05 * k, -22, RNG.uniform(-.5, .5))
    t1 = W("about", after=t0)
    for k in range(66):
        T.put("sfx", pencil_tick(k % 3), t1 + .05 + 0.022 * k, -23 + 4 * k / 66, RNG.uniform(-.6, .6))
    T.cues.append(dict(cue="osworld_cell_ticks", stem="sfx", t=round(t0 + .35, 2), dur=2.0, gain_db=-22, why="12 then 66 cells tick on", made="pencil-tick model, two bursts of 12 and 66, rotating takes"))
    two7 = W("two point seven")
    T.silence(two7 - 0.35, two7, ["music", "room", "pulse"], -60, "0.3 s silence before 'two point seven'")
    clk = W("analog clock")
    T.silence(W("clock", after=clk), W("percent,", after=W("Fifty point one")) + 0.2, ["music", "pulse"], -60, "bed drops out on 'clock'")
    T.put("sfx", clock_tick(0), W("Fifty point one") + F, -10, 0, "clock_tick_50_1", "the ring fills to 50.1%", "modal clock-case resonances + click, convolution room")
    T.put("sfx", chunk_clunk(), W("cannot reliably") + F, -10, 0, "wall_clunk", "split wall slides off the clock", "steel plate modal model with 5 inharmonic partials")
    t0 = W("Generative")
    k = 0
    tk = t0 + 0.15
    while k < 53:
        T.put("sfx", pencil_tick(k % 3), tk, -21, RNG.uniform(-.4, .4))
        k += 1
        tk += 0.015 + 0.06 * (k / 53) ** 3
    T.cues.append(dict(cue="counter_ticks_53", stem="sfx", t=round(t0 + .15, 2), dur=round(tk - t0, 2), gain_db=-21, why="53% counter runs and slows", made="pencil ticks, intervals growing cubically so the counter slows to a stop"))
    s5 = B[5]["start"]
    T.silence(s5 - 0.5, s5 - 0.02, ["music", "room", "pulse"], -60, "0.5 s silence before chapter 3")
    # ---- chapter 3
    fab = room_tone(B[5]["end"] - s5 + 3, "fab")
    fab *= np.minimum(np.minimum(1, tt(len(fab) / SR) / 1.5), np.maximum(0, (len(fab) / SR - tt(len(fab) / SR)) / 1.0))[: len(fab)]
    T.put("room", fab, s5 - 0.3, -33, cue="room_fab_air_handler", why="chapter 3, chip fab", made="pink noise low-passed 700 Hz + 103 Hz fan tone")
    T.put("sfx", sub_swell(0.9), W("spent") - 0.8, -14, 0, "sub_swell_wipe", "capex wipe", "reversed sub thud (felt swell, no riser)")
    T.put("sfx", sub_swell(1.1), W("puts the crossing") - 0.9, -12, 0, "sub_swell_crossing", "capex and cash flow lines cross", "reversed sub thud, 1.1 s")
    T.silence(W("about now.", end=True) - 0.05, W("Almost every") - 0.05, ["music", "pulse", "room"], -60, "0.4 s silence after the crossing")
    tw = W("Taiwan,")
    T.silence(tw - 0.05, tw + 3.0, ["music", "pulse", "room"], -6, "everything drops 6 dB at once on 'Taiwan'")
    # ---- valley 1
    s6, e6 = B[6]["start"], B[6]["end"]
    hum_d = (B[7]["start"] - s6) + 1.0
    hm = (mains_hum(hum_d) * .8 + wind(hum_d, np.random.default_rng(31)) * 1.5)
    hm *= np.minimum(np.minimum(1, tt(hum_d) / .8), np.maximum(0, (hum_d - tt(hum_d)) / .8))[: len(hm)]
    T.put("room", norm(hm, .9), s6 - 0.2, -30, cue="hum_wind_valley1", why="valley 1, substation at dusk: the quietest 14 s", made="60 Hz mains harmonics (detuned, slow beat) + band-passed pink noise gusts")
    T.silence(s6 - 0.2, B[7]["start"] - 0.2, ["music", "pulse"], -80, "music out entirely")
    T.put("sfx", pitch(chunk_clunk(), -4), W("just over") + F, -22, .5, "relay_clunk_distant", "distant relay at the substation", "steel plate model pitched down 4 semitones, heavy low-pass and hall")
    # ---- chapter 4
    T.put("sfx", paper_set_down(0), W("nineteen") + F, -10, -.2, "paper_stack_set_down", "19 figures disappear", "thump modal + granular paper flutter")
    T.put("sfx", chair_creak(), W("young") - 0.1, -22, .4, "chair_creak", "once, at 'young people'", "stick-slip friction oscillator, band-passed 300-1800 Hz")
    for i, nm in enumerate(("April,", "August,")):
        for j in range(3):
            T.put("sfx", paper_flick(j + 3 * i), W(nm, after=250) + F + .08 * j, -14 - 2 * (j == 0), (-.3, .3)[i], f"flick_{nm.strip(',').lower()}" if j == 0 else None, "math preprint column rises", "paper flick model, ascending trio")
    for i, nm in enumerate(("classify", "acknowledgments,", "humans", "two hundred")):
        T.put("sfx", pencil_tick(i), W(nm) + F, -16, -.2 + .13 * i, f"pencil_tick_{i+1}" if i in (0, 3) else None, "row checked by a human", "pencil-tick model, different take each time")
    T.silence(W("public.", end=True) - 0.3, W("public.", end=True) - 0.0, ["music"], -12, "0.3 s dip before the cut")
    # ---- chapter 5
    T.put("sfx", paper_slide(0.5, 1), W("In Europe") - .1, -17, 0, "calendar_rustle", "wall calendar appears", "granular paper slide, take 2")
    for i, (ph, aft) in enumerate((("second of August", 0), ("December 2027", 0), ("until August", 0))):
        try:
            tt0 = W(ph)
        except KeyError:
            tt0 = W(ph.split()[0])
        T.put("sfx", paper_tear(i), tt0 + F, -10, (-.3, 0, .3)[i], f"page_tear_{i+1}", "calendar month page tears away", "granular paper cloud with torn-edge 19-29 Hz flutter, 3 takes")
    T.put("sfx", shelf_knock(), W("Courts") - 0.1, -13, 0, "shelf_knock", "courts cut-in", "modal wood (4 partials) with room")
    T.put("sfx", rubber_stamp(3), W("three thousand") + F, -10, 0, "stamp_3000", "'~$3,000' stamped on one spine", "rubber stamp model, take 4 (differs from cold open)")
    th31 = W("thirty-one")
    T.silence(th31 - .1, th31 + 1.6, ["music"], -8, "bed dips for the 31% number")
    # ---- chapter 6: the one riser and impact
    brk = W("out of a sealed")
    imp_t = brk + 0.12
    T.put("sfx", mech_scrape(4.0), imp_t - 4.0, -9, 0, "RISER_scrape", "ONLY RISER: a test environment boxed in on a grid", "stick-slip friction into a steel-plate resonator bank, accelerating")
    T.put("sfx", steel_impact(), imp_t + F, -3, 0, "IMPACT_wall_cut", "ONLY IMPACT: the line cuts the wall (1 frame after picture)", "steel plate modal model, 8 inharmonic partials, 2.5 s convolution hall")
    T.silence(imp_t + 0.05, W("They wanted") - 0.05, ["music", "pulse", "room"], -60, "engineered silence after the impact")
    t48 = W("forty-eight")
    T.put("sfx", sub_thud(1.4), t48 + F, -6, 0, "sub_thud_48", "48% bar lands", "pitch-dropping sine body with saturated noise")
    z = W("Zero.")
    T.silence(z - 0.05, z + 0.4, ["music", "pulse", "room", "sfx"], -60, "0.4 s total silence on 'zero'")
    t0 = W("Stanford counts")
    for k in range(260):
        u = k / 260
        T.put("sfx", relay_tick(np.random.default_rng(5000 + k)), t0 + 6.0 * (1 - (1 - u) ** 0.55) , -29 + 8 * (1 - u), RNG.uniform(-.9, .9))
    T.cues.append(dict(cue="incident_ticking", stem="sfx", t=round(t0, 2), dur=6.0, gain_db=-24, why="362 incidents tick, thinning out", made="260 relay ticks with density thinning toward silence"))
    # ---- valley 2
    s10 = B[10]["start"]
    rt2 = room_tone(B[10]["end"] - s10 + 6.0, "office", np.random.default_rng(1800))
    rt2 *= np.minimum(1, tt(len(rt2) / SR) / 1.2)[: len(rt2)]
    T.put("room", rt2, s10 - 0.3, -33, cue="room_office_return", why="beat 1 room tone returns; to the end, clean cut", made="same room tone model and seed as the cold open")
    T.silence(W("patched.") + 0.05, W("patched.", end=True) + 1.0, ["music"], -60, "music out, 1.0 s silence after 'patched'")
    T.put("sfx", low_note(), W("hands off") - 0.2, -17, 0, "held_low_note", "hands off the wheel; held under the last line", "Karplus-Strong string D2 + D1 through a 3 s hall")
    T.silence(W("pretend", end=False) + 0.9, W("The bug") - 0.05, ["music"], -60, "1.2 s silence after the line")
    # ---- heartbeat motif, evolving
    def beats(t0, t1, bpm0, bpm1, irregular=0.0, gain=-26):
        t = t0
        out = []
        while t < t1:
            u = (t - t0) / max(t1 - t0, 1)
            bpm = bpm0 + (bpm1 - bpm0) * u
            out.append((t, u))
            t += 60.0 / bpm * (1 + irregular * RNG.uniform(-1, 1))
        return out

    def lubdub(r):
        a = modal([52, 104], [20, 30], [1, .4], .35, r)
        b = modal([46, 92], [22, 32], [1, .4], .3, r) * 0.7
        y = np.zeros(int(.6 * SR))
        y[: len(a)] += a
        y[int(.2 * SR): int(.2 * SR) + len(b)] += b
        return sat(y, 1.4)
    plan = [(title_t + 5.0, B[5]["start"] + 14, 54, 62, 0.0, "title to chapter 3"),
            (B[5]["start"] + 14, s6 - 0.3, 70, 78, 0.0, "chapter 3 quickens by 8 BPM"),
            (B[7]["start"] + 1, B[8]["end"], 56, 58, 0.0, "chapters 4 and 5, level"),
            (B[9]["start"] + 14, B[9]["end"] - 2, 64, 92, 0.05, "chapter 6, irregular and climbing"),
            (B[10]["start"] + 2, W("report", end=False) + 0.2, 56, 40, 0.0, "valley 2: slows to nothing at 'report'")]
    for (a0, a1, b0, b1, irr, label) in plan:
        for k, (tb, u) in enumerate(beats(a0, a1, b0, b1, irr)):
            r = np.random.default_rng(7000 + int(tb * 10))
            hb = lubdub(r)
            env = min(1, (tb - a0) / 3.0, (a1 - tb) / 2.0) if (a1 - a0) > 6 else 1
            T.put("pulse", hb, tb, -22 + 3 * u + 20 * np.log10(max(env, 0.01)))
        T.cues.append(dict(cue="heartbeat_motif", stem="pulse", t=round(a0, 2), dur=round(a1 - a0, 2), gain_db=-22, why=label, made="lub-dub from two damped sub partials (52/104 Hz, 46/92 Hz) with tape saturation; tempo %d to %d bpm" % (b0, b1)))
    return T


def write(T):
    STEM.mkdir(parents=True, exist_ok=True)
    SFXD.mkdir(parents=True, exist_ok=True)
    for k, v in T.stems.items():
        # final per-stem safety: no clipping
        pk = np.max(np.abs(v))
        if pk > 0.98:
            v = v * 0.98 / pk
        sf.write(STEM / f"{k}.wav", v.astype(np.float32), SR, subtype="PCM_24")
    (AUD / "cues.json").write_text(json.dumps(dict(cues=sorted(T.cues, key=lambda c: c["t"]), duck=T.duck), indent=1))
    lines = ["# Sound cues", "",
             "Generated by `scripts/make_sfx.py`. Every cue is timed to a word in `assets/audio/vo/words.json` and has an on-screen cause. "
             "All sounds are synthesized from physical models or processed noise (no stock whooshes, dings or sine-tone risers). "
             "Levels are gains in dB applied to peak-normalized cue sources, before the master mix. Times are film seconds.", "",
             "| Start (s) | Length (s) | Cue | Stem | Level (dB) | On-screen cause | Made from |", "|---|---|---|---|---|---|---|"]
    for c in sorted(T.cues, key=lambda c: c["t"]):
        lines.append(f"| {c['t']:.2f} | {c['dur']:.2f} | {c['cue']} | {c['stem']} | {c['gain_db']} | {c['why']} | {c['made']} |")
    lines += ["", "## Engineered silences and ducks", "", "| From (s) | To (s) | Targets | Gain (dB) | Why |", "|---|---|---|---|---|"]
    for d in sorted(T.duck, key=lambda d: d["t0"]):
        lines.append(f"| {d['t0']:.2f} | {d['t1']:.2f} | {', '.join(d['targets'])} | {d['gain_db']} | {d['why']} |")
    lines += ["", "Heartbeat motif: tempo schedule above evolves 54 to 62 bpm (title), 70 to 78 (chapter 3), 56 to 58 (chapters 4 and 5), 64 to 92 irregular (chapter 6), 56 to 40 stopping at the final word (valley 2).",
              "The riser (`RISER_scrape`) and impact (`IMPACT_wall_cut`) occur exactly once, in chapter 6.", ""]
    (SFXD / "CUES.md").write_text("\n".join(lines))
    print(f"{len(T.cues)} cue groups, {len(T.duck)} silences")


if __name__ == "__main__":
    write(build())
