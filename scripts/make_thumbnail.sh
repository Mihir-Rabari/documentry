#!/usr/bin/env bash
# Build assets/thumbnail.jpg (1280x720, YouTube) from the original HyperFrames design in thumbnail/index.html.
# Same fonts and palette as the film (EB Garamond, Inter; charcoal, bone white, one amber accent). No third-party art.
set -e
cd "$(dirname "$0")/.."
export PATH=${AIDOC_REF:-$(cd "$(dirname "$0")/../.." && pwd)/_ref}/bin:$PATH
OUT=$(cd thumbnail && npx -y hyperframes@0.9.100 snapshot --no-end --at 0.5 2>&1 | grep -o '/[^ ]*frame-00-at-0.5s.png' | head -1)
[ -s "$OUT" ] || { echo "snapshot failed"; exit 1; }
ffmpeg -v error -y -i "$OUT" -vf "scale=1280:720:flags=lanczos" -q:v 3 assets/thumbnail.jpg
ffprobe -v error -show_entries stream=width,height -of csv=p=0 assets/thumbnail.jpg
du -h assets/thumbnail.jpg
