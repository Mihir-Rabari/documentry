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
FILM_S = 445.0      # about 435 s of narration and silence plus the 10 s end card (see scripts/wordcount.py)

# Estimated beat windows on the film (from script/SCRIPT.md at 2.33 words/s plus designed pauses).
# make_vo.py measures the real windows and writes them to assets/audio/vo/vo_timing.json.
BEAT_WINDOWS = {
    1: (0.0, 19.0), 2: (19.0, 27.0), 3: (27.0, 77.0),
    4: (77.0, 161.0), 5: (162.0, 226.0), 6: (227.0, 296.0),
    7: (297.0, 352.0), 8: (353.0, 401.0), 9: (401.0, 437.0),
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
