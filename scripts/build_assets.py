#!/usr/bin/env python3
"""Regenerate every media asset in order. Needs the Kokoro venv: /projects/sandbox/_ref/venv/bin/python
(see README) and FFmpeg on PATH (scripts/common.py adds /projects/sandbox/_ref/bin).
Usage: python3 scripts/build_assets.py [--skip-images]
Each step re-executes with the venv interpreter."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = os.environ.get("AIDOC_REF", "/projects/sandbox/_ref")
PY = os.environ.get("AIDOC_PY", REF + "/venv/bin/python")
env = dict(os.environ, HF_HOME=os.environ.get("HF_HOME", REF + "/hf"), MPLCONFIGDIR=os.environ.get("MPLCONFIGDIR", REF + "/mpl"))
steps = []
steps.append(["make_vo.py"])
steps += [["shots.py"], ["make_music.py"], ["make_sfx.py"], ["mix.py"], ["write_manifest_audio.py"]]
for s in steps:
    print("==", " ".join(s), flush=True)
    subprocess.run([PY, str(HERE / s[0])] + s[1:], check=True, env=env, cwd=HERE)
