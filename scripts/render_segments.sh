#!/usr/bin/env bash
# Render the film in 30 s segments (long single renders exceed the tool timeout in the sandbox), then concat.
# usage: scripts/render_segments.sh FROM_INDEX TO_INDEX [quality]; segment k covers [30k, min(30k+30, film end))
set -e
cd "$(dirname "$0")/.."
AIDOC_REF=${AIDOC_REF:-$(cd "$(dirname "$0")/../.." && pwd)/_ref}
export PATH=$AIDOC_REF/bin:$PATH HF_HOME=${HF_HOME:-$AIDOC_REF/hf}
mkdir -p renders/seg
Q=${3:-looks}
for k in $(seq $1 $2); do
  s=$((k*30)); e=$((s+30)); END=${FILM_END:-$(python3 -c "import json;print(json.load(open('assets/audio/vo/vo_timing.json'))['film_duration'])")}
  awk "BEGIN{exit !($e > $END)}" && e=$END
  f=renders/seg/seg-$(printf %02d $k).mp4
  [ -s "$f" ] && { echo "skip $f"; continue; }
  npx -y hyperframes@0.9.100 render --quality $Q --workers 4 --start $s --end $e -o $f >renders/seg/log-$k.txt 2>&1
  grep -E "rendered in" renders/seg/log-$k.txt | head -1 | sed "s|^|seg $k: |"
done
