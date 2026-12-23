#!/usr/bin/env bash
# Build renders/thumbnail.jpg (1280x720) from a graded real b-roll frame plus title text in the film palette.
set -e
cd "$(dirname "$0")/.."
AIDOC_REF=${AIDOC_REF:-$(cd .. && pwd)/_ref}
export PATH=$AIDOC_REF/bin:$PATH
PY=${AIDOC_PY:-$AIDOC_REF/venv/bin/python}
(cd scripts && $PY make_thumbnail.py)
ffprobe -v error -show_entries stream=width,height -of csv=p=0 renders/thumbnail.jpg
