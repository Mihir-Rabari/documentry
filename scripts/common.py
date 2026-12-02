"""Shared paths and helpers for the asset scripts."""
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = Path(os.environ.get("AIDOC_REF", "/projects/sandbox/_ref"))
MODELS = REF / "models"
SR = 24000          # Kokoro native rate
MIX_SR = 48000      # film audio rate
FILM_S = 420.0

# Beat windows on the 420 s film (from script/SCRIPT.md headers).
BEAT_WINDOWS = {
    1: (0.0, 36.0), 2: (36.0, 44.0), 3: (44.0, 102.0), 4: (102.0, 161.0),
    5: (161.0, 206.0), 6: (206.0, 221.0), 7: (221.0, 281.0), 8: (281.0, 322.0),
    9: (322.0, 376.0), 10: (376.0, 420.0),
}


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
