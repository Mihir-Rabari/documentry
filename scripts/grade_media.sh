#!/usr/bin/env bash
# One cool/neutral grade for all real media (analysis/STYLE_ANALYSIS_V3_PALETTE.md).
# Step 1 removes ~90% of each asset's own colour cast (scripts/grade_gains.py -> script/grade_gains.json), step 2 is the shared cool filmic grade, step 3 (suppress_warm.py, run on each freshly graded asset) pulls the gold/amber hue band out.
# Reads proxies/photos from $AIDOC_REF/media, writes graded copies to assets/media/ (gitignored).
# Vignette and the shared film grain are CSS overlays in the composition so cards sit in the same world;
# 720p-upscaled clips also get temporal noise baked in to hide the upscale.
set -e
cd "$(dirname "$0")/.."
REF=${AIDOC_REF:-$(cd .. && pwd)/_ref}
export PATH=$REF/bin:$PATH
OUT=assets/media; mkdir -p $OUT
[ script/grade_gains.json -nt $0 ] && [ script/grade_gains.json -nt scripts/grade_gains.py ] || ${PY:-$REF/venv/bin/python} scripts/grade_gains.py
# lifted blacks (~6%, blue-leaning), highlights capped ~93%, sat 0.85, contrast 1.04, cool shadows, neutral highlights
G2="curves=r='0/0.055 1/0.93':g='0/0.06 1/0.93':b='0/0.068 1/0.93',eq=saturation=0.85:contrast=1.04,colorbalance=rs=-0.03:gs=0.0:bs=0.03:rm=-0.01:bm=0.02:rh=0:gh=0:bh=0"
# per-asset neutralising gains as a colorchannelmixer filter
gfilter() { python3 -c "import json,sys;g=json.load(open('script/grade_gains.json'))['$1']['gains'];print('colorchannelmixer=rr=%s:gg=%s:bb=%s'%tuple(g))"; }
for f in $REF/media/proxy/V*.mp4; do
  b=$(basename $f .mp4)
  [ -s $OUT/$b.mp4 ] && [ $OUT/$b.mp4 -nt $0 ] && continue
  ffmpeg -loglevel error -y -i $f -t 14 -vf "$(gfilter $b),$G2,noise=alls=6:allf=t,fps=30,format=yuv420p" -an \
    -c:v libx264 -preset veryfast -crf 21 -g 6 -movflags +faststart $OUT/$b.mp4
  ${PY:-$REF/venv/bin/python} scripts/suppress_warm.py --force $b
  echo "graded $b"
done
for f in $REF/media/photo/P*.jpg; do
  b=$(basename $f .jpg)
  [ -s $OUT/$b.jpg ] && [ $OUT/$b.jpg -nt $0 ] && continue
  ffmpeg -loglevel error -y -i $f -vf "scale='min(2800,iw)':-2,$(gfilter $b),$G2" -q:v 3 $OUT/$b.jpg
  ${PY:-$REF/venv/bin/python} scripts/suppress_warm.py --force $b
  echo "graded $b"
done
# shared film grain tile (monochrome noise, blended with overlay at 10% in the fx composition)
[ -s $OUT/grain.png ] || ffmpeg -loglevel error -y -f lavfi -i "color=c=gray:s=256x256,noise=alls=70:allf=u" -frames:v 1 $OUT/grain.png
