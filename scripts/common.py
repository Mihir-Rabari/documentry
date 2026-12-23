"""Shared paths and helpers for the asset scripts."""
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = Path(os.environ.get("AIDOC_REF", str(ROOT.parent / "_ref")))  # default: sibling _ref dir next to the repo
MODELS = REF / "models"
SR = 24000          # Kokoro native rate
MIX_SR = 48000      # film audio rate
END_CARD_S = 3.5   # brand end plate after the last spoken word


def ensure_path():
    ref_bin = str(REF / "bin")
    if ref_bin not in os.environ["PATH"].split(":"):
        os.environ["PATH"] = ref_bin + ":" + os.environ["PATH"]


ensure_path()


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def parse_beats(path=None):
    """Return {beat_number: vo_text_with_pause_markers} from SCRIPT.md."""
    path = path or ROOT / "script" / "SCRIPT.md"
    beats, cur = {}, None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^##+\s+Beat\s+(\d+)", line)
        if m:
            cur = int(m.group(1))
        if line.startswith("VO: ") and cur is not None:
            beats[cur] = line[4:].strip()
    return beats


def clean(vo):
    """Spoken text of a VO line: drop [bracket] directions and *emphasis* marks."""
    return re.sub(r"\*", "", re.sub(r"\[[^\]]*\]", " ", vo))


def spoken_tokens(vo):
    """[(token, emphasised)] in spoken order. *a b* emphasises every word between the asterisks."""
    out, on = [], False
    for tok in re.sub(r"\[[^\]]*\]", " ", vo).split():
        starts, ends = tok.startswith("*"), tok.rstrip(".,;:!?").endswith("*") or tok.endswith("*")
        if starts:
            on = True
        t = tok.replace("*", "")
        out.append((t, on))
        if ends:
            on = False
    return out


def _find(words, phrase):
    """Index of the first word of `phrase` (space separated, punctuation ignored) in words.json."""
    toks = [re.sub(r"[^a-z0-9$]", "", t.lower()) for t in phrase.split()]
    norm = [re.sub(r"[^a-z0-9$]", "", w["text"].lower()) for w in words]
    for i in range(len(words) - len(toks) + 1):
        if norm[i:i + len(toks)] == toks:
            return i
    raise KeyError(phrase)


def silence_windows():
    """Designed silences (no music, room tone or sfx) in a fast reel: one short drop right before the turn.
    Returns [(t0, t1, label)] from the real word times."""
    import json
    words = json.loads((ROOT / "assets/audio/vo/words.json").read_text())
    a = _find(words, "But the price moved")
    t = words[a]["start"]
    return [(round(t - 0.45, 2), round(t - 0.02, 2), "drop before the turn")]
