#!/usr/bin/env bash
# Render the film in 30 s segments (long single renders exceeded the tool timeout in the sandbox), then concat.
# usage: scripts/render_segments.sh FROM_INDEX TO_INDEX [quality]; segment k covers [30k, 30k+30)
set -e
cd "$(dirname "$0")/.."
export PATH=/projects/sandbox/_ref/bin:$PATH
Q=${3:-looks}
for k in $(seq $1 $2); do
  s=$((k*30)); e=$((s+30))
  f=renders/seg/seg-$(printf %02d $k).mp4
  [ -s "$f" ] && { echo "skip $f"; continue; }
  if [ $k -ge 14 ]; then npx -y hyperframes@0.9.100 render --quality $Q --workers 4 --start $s --end 425.21 -o $f >renders/seg/log-$k.txt 2>&1
  else npx -y hyperframes@0.9.100 render --quality $Q --workers 4 --start $s --end $e -o $f >renders/seg/log-$k.txt 2>&1; fi
  grep -E "rendered in" renders/seg/log-$k.txt | head -1 | sed "s|^|seg $k: |"
done
