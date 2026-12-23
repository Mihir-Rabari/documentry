#!/usr/bin/env bash
# Photo grade, vignette and grain via hyperframes media-treatment (run after scripts/build_comp.py).
# SPEC: saturation 78%, +4% contrast, 6% vignette, 2.5% grain on photographs.
set -e
cd "$(dirname "$0")/.."
export PATH=${AIDOC_REF:-$(cd "$(dirname "$0")/../.." && pwd)/_ref}/bin:$PATH
for f in $(grep -l '<img' compositions/*.html); do
  npx -y hyperframes@0.9.100 media-treatment --file "$f" --selector "img.ph" \
    --grading '{"adjust":{"saturation":-0.22,"contrast":0.04},"details":{"vignette":0.06,"grain":0.025}}' --apply --json >/dev/null 2>&1
  echo "graded $f"
done
