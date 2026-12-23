#!/usr/bin/env python3
"""Turn the [S recipe|k:v] shot markers in script/SCRIPT.md into script/shots.json and script/STORYBOARD.md.

A marker starts a shot at the next spoken word (minus LEAD seconds so picture leads voice). The first marker of a
beat starts at the beat window start, a marker at the very end of a beat starts at the last word's end, and every
shot ends where the next one starts, so the film is covered with no gaps. Times come from
assets/audio/vo/words.json and vo_timing.json, so a new voice take retimes everything.

Usage: python3 scripts/shots.py            (writes the files, prints a duration report)
"""
import json
import random
import re
from collections import Counter
from common import ROOT

LEAD = 0.08
MIN_S, MAX_S = 0.5, 3.5


def load():
    words = json.loads((ROOT / "assets/audio/vo/words.json").read_text())
    timing = json.loads((ROOT / "assets/audio/vo/vo_timing.json").read_text())
    return words, timing


def parse_markers(path=None):
    """Return [(beat, word_index_global, n_words_before_in_beat, recipe, args, spoken_text_following)]."""
    beat, out, wi, first_idx = None, [], 0, {}
    for line in (path or ROOT / "script" / "SCRIPT.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^##+\s+Beat\s+(\d+)", line)
        if m:
            beat = int(m.group(1))
        if not line.startswith("VO: ") or beat is None:
            continue
        first_idx[beat] = wi
        for tok in re.split(r"(\[[^\]]*\])", line[4:]):
            if tok.startswith("[S "):
                # A pipe starts a new argument only when followed by "key:" (lowercase key), so list values
                # such as rows, events and nodes can contain pipes themselves.
                parts = re.split(r"\|(?=[a-z][a-z_0-9]*:)", tok[3:-1])
                args = {}
                for p in parts[1:]:
                    k, _, v = p.partition(":")
                    args[k] = v
                out.append(dict(beat=beat, wi=wi, recipe=parts[0].strip(), args=args))
            elif tok.startswith("["):
                continue
            else:
                wi += len(tok.split())
    return out, first_idx, wi


def build():
    words, timing = load()
    marks, first_idx, total = parse_markers()
    assert total == len(words), (total, len(words))
    film = timing["film_duration"]
    shots = []
    for k, m in enumerate(marks):
        b = m["beat"]
        beat_first = first_idx[b]
        win0 = timing["beats"][str(b)]["window"][0]
        if m["wi"] == beat_first and not any(s["beat"] == b for s in shots):
            t = win0
        elif m["wi"] >= len(words) or (k + 1 == len(marks) and m["wi"] == total):
            t = words[-1]["end"] + 0.1
        else:
            t = max(words[m["wi"]]["start"] - LEAD, win0)
        t += float(m["args"].get("dt", 0))
        shots.append(dict(id="S%03d" % (k + 1), beat=b, t0=round(t, 3), recipe=m["recipe"], args=m["args"], word=words[min(m["wi"], len(words) - 1)]["text"]))
    for i, s in enumerate(shots):
        s["t1"] = round(shots[i + 1]["t0"] if i + 1 < len(shots) else film, 3)
        s["dur"] = round(s["t1"] - s["t0"], 3)
    return shots, film


# ---------------------------------------------------------------------------------------------------------------------
# v4 edit grammar (analysis/STYLE_ANALYSIS_V4.md sections 2 and 8): the markers give the story beats, this pass cuts them
# to the measured rhythm. Cuts land 1 to 2 frames before a word onset, inside the narration (J/L: the voice runs across
# the picture change), bursts of 0.33 s carry lists and long holds carry the thesis lines.
FPS = 30
TEXT_G = {"stat", "date", "doc", "quote", "split", "swap", "hero"}    # text over a background clip or photo: text overlay, picture cuts underneath
HOLD = {"dots", "bars", "endplate", "linecard", "typed", "blocks", "typecard"}   # held graphic cards, never split
RHYTHM = [0.5, 4.0, 0.6, 0.5, 3.2, 0.5, 0.6, 2.5]   # target piece lengths in seconds, cycled (holds of 2 to 3 s between the bursts)
JITTER = [1, 2, 1, 0, 2, 1]     # frames before the word onset
LOOSE = [-8, 6, -5, 10, -11, 5, -6, 8, -9, 12, 7, -7]   # J (negative, picture leads) and L (positive, picture follows) offsets in frames for cuts that do not sit on a word onset
LOOSE_EVERY = 3     # every Nth piece cut is loosened
MIN_PIECE = 0.55
BURST_F = [5, 4, 6, 4, 4, 7, 4, 5, 4, 6, 4, 5]   # burst piece lengths in frames (4 to 8 frames, the references run 3 to 12), cycled; cuts sit on the frame grid, not on words
NEAR = 4 / FPS     # a loosened cut keeps at least this distance from every word onset
LIT = {"P%02d" % i for i in list(range(1, 17)) + [30]} | {"V01", "V02", "V11", "V12", "V08", "V09", "V21"}   # people, the Facebook campus, the apps, money and the city when the line names them: the picture is the thing the words say


def fr(t):
    return round(round(t * FPS) / FPS, 4)


def clip_len():
    m = json.loads((ROOT / "script" / "media_manifest.json").read_text())
    return {a["id"]: a["proxy"]["duration_s"] for a in m["assets"] if a["id"].startswith("V")}


# Pictures of the same subject. A cut between two crops of one clip is nearly invisible (the real cut detector on the render
# missed 33 of 99 designed cuts), so a later piece of a shot switches to another asset of the same pool: same meaning, new picture.
POOLS = [["V03", "V14", "V17", "V05", "V15", "V04"], ["V06", "V18", "V19", "V07", "V20", "V13"], ["V01", "V12", "V11", "V02"],
         ["V08", "V09", "V10", "V21", "P21", "P23", "P24", "P22", "P20"], ["P06", "P07", "P08", "P09", "P10", "P11"], ["P12", "P13", "P14", "P27"],
         ["P15", "P16", "P28", "P29"], ["P17", "P18", "P19"], ["P04", "P05", "P30"], ["P02", "P03"], ["P25", "P26", "P27"]]


def alt_media(mid, k):
    for pool in POOLS:
        if mid in pool:
            i = pool.index(mid)
            return pool[(i + k) % len(pool)]
    return mid


def variant(args, k, mkey, dur, clips):
    """Arguments for piece k of a shot: a different asset of the same subject (or a different crop), so a jump cut shows a new picture."""
    a = dict(args)
    mid = a.get(mkey, "")
    if k == 0 or not mid:
        return a
    mid = a[mkey] = alt_media(mid, k)
    if mid.startswith("V"):
        ln = clips.get(mid, 10.0)
        ss = float(a.get("ss", 0)) + 1.7 * k + 0.9
        a["ss"] = "%.2f" % (ss % max(ln - dur - 0.3, 0.1))
        a["zoom"] = "0.12" if k % 2 else "0"
        a["dir"] = "out" if k % 2 else "in"
        a["fx"] = str(float(a.get("fx", 50)) + (12 if k % 2 else -8))
    else:
        j = k % 4
        a["zoom"] = ["0", "0.14", "0.04", "0.2"][j]
        a["dir"] = ["in", "in", "l" if k % 8 < 4 else "r", "out"][j]
        a["fx"] = str(min(max(float(a.get("fx", 50)) + [0, 0, 14 if k % 8 < 4 else -14, -6][j], 5), 95))
        a["fy"] = str(float(a.get("fy", 40)) if j in (1, 3) else float(a.get("fy", 50)))
    return a


def burst_cuts(t0, t1, k0):
    """Cuts every 4 to 8 frames on the frame grid through the window (a list line or photo run). Returns (cuts, next index)."""
    n0, n1 = round(t0 * FPS), round(t1 * FPS)
    pos, cuts, i = n0, [], k0
    while True:
        nxt = pos + BURST_F[i % len(BURST_F)]
        if n1 - nxt < 4:
            break
        cuts.append(round(nxt / FPS, 4))
        pos, i = nxt, i + 1
    return cuts, i


def pieces(t0, t1, onsets, all_onsets, rhythm_i):
    """Cut times inside (t0, t1). Most sit 0 to 2 frames before a word onset; every LOOSE_EVERY-th is moved 5 to 12 frames
    off the onset (J: the picture leads the word, L: the picture follows it) and kept clear of every other onset.
    Returns (cuts, next rhythm index)."""
    cuts, cur, i = [], t0, rhythm_i
    while True:
        tgt = RHYTHM[i % len(RHYTHM)]
        lo = cur + MIN_PIECE
        cand = [o for o in onsets if lo <= o - 0.06 and o <= t1 - MIN_PIECE]
        if not cand:
            break
        o = min(cand, key=lambda x: abs(x - (cur + tgt)))
        c = fr(o - JITTER[(len(cuts) + i) % len(JITTER)] / FPS)
        if i % LOOSE_EVERY == LOOSE_EVERY - 1:
            for q in range(len(LOOSE)):
                x = fr(o + LOOSE[(i + q) % len(LOOSE)] / FPS)
                if lo <= x <= t1 - MIN_PIECE and min(abs(x - w) for w in all_onsets) >= NEAR:
                    c = x
                    break
        cuts.append(c)
        cur = c
        i += 1
    return cuts, i


def loosen_starts(base, onsets):
    """Move the start of every third picture shot (photo or footage, not first in its beat, no caption plate) 6 to 10 frames
    off its word: the picture leads the voice (J) or follows it (L). The previous shot's end moves with it."""
    n = 0
    for i, s in enumerate(base):
        if i == 0 or s["recipe"] not in ("photo", "footage") or s["args"].get("imgs") or s["args"].get("name") or base[i - 1]["beat"] != s["beat"]:
            continue
        n += 1
        if n % 3:
            continue
        for q in range(len(LOOSE)):
            x = fr(s["t0"] + LOOSE[(n + q) % len(LOOSE)] / FPS)
            if min(abs(x - w) for w in onsets) >= NEAR and base[i - 1]["t0"] + 0.9 <= x <= s["t1"] - 0.9:
                s["t0"] = base[i - 1]["t1"] = x
                break
    return base


def refine(base, words, clips):
    onsets = [w["start"] for w in words]
    base = loosen_starts(base, onsets)
    out, ri, bi = [], 0, 0
    for s in base:
        r, a = s["recipe"], s["args"]
        t0, t1 = fr(s["t0"]), fr(s["t1"])
        mkey = "clip" if r == "footage" else ("img" if r == "photo" else ("bg" if r in TEXT_G else None))
        burst = bool(a.get("imgs")) and r == "photo"
        if r in HOLD or a.get("hold") or a.get("name") or mkey is None:
            cuts = []
        else:
            if burst:
                cuts, bi = burst_cuts(t0, t1, bi)
            else:
                cuts, ri = pieces(t0, t1, [o for o in onsets if t0 < o < t1], onsets, ri)
        bounds = [t0] + cuts + [t1]
        for k in range(len(bounds) - 1):
            a0, b0 = bounds[k], bounds[k + 1]
            d = dict(beat=s["beat"], t0=a0, t1=b0, dur=round(b0 - a0, 3), word=s["word"], parent=s["id"], burst=burst)
            if k == 0:
                d.update(recipe=r, args=dict(a))
                if burst:
                    d["args"]["img"] = a["imgs"].split(",")[0]
                if r in TEXT_G and len(bounds) > 2:
                    d["span_t1"] = t1
            else:
                aa = variant(a, k, mkey, b0 - a0, clips)
                if burst:
                    pool = a["imgs"].split(",")
                    assert len(set(pool)) == len(pool) and k < len(pool), "burst %s: %d pieces need %d distinct images" % (s["id"], len(bounds) - 1, len(bounds) - 1)
                    aa["img"] = pool[k]
                if r in TEXT_G:   # text stays on screen (lead shot overlay), the picture underneath changes
                    d.update(recipe="cut", args=dict(bg=aa.get("bg"), ss=aa.get("ss", "0"), dir=aa.get("dir", "in"), fx=aa.get("fx", "50"), fy=aa.get("fy", "50"),
                                                     zoom=aa.get("zoom", "0"), dim=str(DIMS.get(r, 0.5)), lead=s["id"]))
                else:
                    d.update(recipe=r, args=aa)
            out.append(d)
    for i, s in enumerate(out):
        s["id"] = "S%03d" % (i + 1)
    lead_of = {}
    for s in out:
        if s["recipe"] != "cut":
            lead_of[s["parent"]] = s["id"]
    for s in out:
        if s["recipe"] == "cut":
            s["args"]["lead"] = lead_of[s["parent"]]
    return out


DIMS = {"stat": .5, "date": .55, "doc": .66, "quote": .55, "split": .6, "swap": .6, "hero": .45}


def classify(s):
    r, a = s["recipe"], s["args"]
    if r in TEXT_G or r in HOLD:
        return "G"
    mid = a.get("clip") or a.get("img") or a.get("bg") or ""   # a cut piece under a persisting text card counts by its picture
    return "L" if mid in LIT else "M"


def plan_transitions(shots):
    """Transition INTO each shot, target mix over the film: hard 50, dissolve 20, whip/zoom 15, flash/dip 10, glitch 5."""
    rng = random.Random(2012)
    n = len(shots) - 1
    want = {"dissolve": .20, "whip": .09, "zoom": .06, "flash": .06, "dip": .04, "glitch": .05}
    quota = {k: round(v * n) for k, v in want.items()}
    forced = {}
    for i, s in enumerate(shots):
        if i == 0:
            forced[i] = "open"
        elif s["recipe"] == "endplate":
            forced[i] = "dip"
        elif s["burst"] and shots[i - 1]["parent"] == s["parent"]:
            forced[i] = "hard"
        elif s["burst"]:
            forced[i] = "whip"
        elif s["beat"] != shots[i - 1]["beat"] and s["beat"] in (3, 6, 7):
            forced[i] = "flash"
        elif s["recipe"] in ("linecard", "typecard", "typed", "dots", "bars"):
            forced[i] = "hard"
    for i, k in forced.items():
        shots[i]["tr"] = k
    for k in forced.values():
        if k in quota:
            quota[k] = max(quota[k] - 1, 0)
    pool = [k for k, q in quota.items() for _ in range(q)]
    free = [i for i in range(1, len(shots)) if i not in forced]
    pool += ["hard"] * max(len(free) - len(pool), 0)
    rng.shuffle(pool)
    for i in free:
        k = pool.pop() if pool else "hard"
        # never two dissolves or three non-hard cuts in a row
        prev = [shots[j].get("tr") for j in (i - 1, i - 2) if j >= 0]
        if (k == "dissolve" and prev[:1] == ["dissolve"]) or (k != "hard" and all(p not in (None, "hard") for p in prev) and len(prev) == 2):
            k = "hard"
        # a glitch belongs on a phone or screen clip, a dissolve never lands on a burst piece
        forced[i] = k
        shots[i]["tr"] = k
    for i, k in forced.items():
        shots[i]["tr"] = k
    return shots


def main():
    base, film = build()
    words, _ = load()
    shots = refine(base, words, clip_len())
    shots = plan_transitions(shots)
    for s in shots:
        s["cls"] = classify(s)
    (ROOT / "script" / "shots.json").write_text(json.dumps(dict(film=film, shots=shots), indent=1))
    d = [s["dur"] for s in shots]
    print(f"{len(shots)} shots, film {film}s, mean {sum(d)/len(d):.2f}s, min {min(d)}, max {max(d)}, cuts/min {(len(shots) - 1) / film * 60:.1f}")
    print("recipes:", dict(Counter(s["recipe"] for s in shots)))
    print("transitions:", dict(Counter(s["tr"] for s in shots)))
    print("classes:", dict(Counter(s["cls"] for s in shots)))
    lines = ["# STORYBOARD", "", f"Generated by `scripts/shots.py` from the markers in `SCRIPT.md` ({len(shots)} shots, {film:.1f} s). Times are film seconds from the real word timestamps.",
             "Cuts sit 0 to 2 frames before a word onset. `Tr` is the transition into the shot, `Cls` is L (literal), M (metaphor or associative) or G (graphic or text card).", "",
             "| # | Time | Dur | Beat | Recipe | Tr | Cls | On screen | Media | At word |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s in shots:
        a = s["args"]
        txt = " / ".join(x for x in [a.get("kicker"), a.get("lead"), a.get("key"), a.get("num") and (a["num"] + " " + a.get("unit", "")), a.get("text"), a.get("title"), a.get("label")] if x and not str(x).startswith("S0"))
        lines.append(f"| {s['id']} | {s['t0']:.2f} to {s['t1']:.2f} | {s['dur']:.2f} | {s['beat']} | {s['recipe']} | {s['tr']} | {s['cls']} | {txt} | {a.get('img') or a.get('clip') or a.get('bg') or ''} | {s['word']} |")
    (ROOT / "script" / "STORYBOARD.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
