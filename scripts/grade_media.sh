#!/usr/bin/env bash
# One grade for all real media (analysis/STYLE_ANALYSIS_V2.md, recipe in script/MEDIA_PLAN.md).
# Reads proxies/photos from $AIDOC_REF/media, writes graded copies to assets/media/ (gitignored).
# Vignette and the shared film grain are CSS overlays in the composition so cards sit in the same world;
# 720p-upscaled clips also get temporal noise baked in to hide the upscale.
set -e
cd "$(dirname "$0")/.."
REF=${AIDOC_REF:-$(cd .. && pwd)/_ref}
export PATH=$REF/bin:$PATH
OUT=assets/media; mkdir -p $OUT
G="curves=all='0/0.07 0.5/0.5 1/0.92',eq=saturation=0.85:contrast=1.04,colorbalance=rs=0.03:gs=0.0:bs=-0.04:rh=0.04:bh=-0.03"
for f in $REF/media/proxy/V*.mp4; do
  b=$(basename $f .mp4)
  [ -s $OUT/$b.mp4 ] && [ $OUT/$b.mp4 -nt $0 ] && continue
  ffmpeg -loglevel error -y -i $f -t 14 -vf "$G,noise=alls=6:allf=t,fps=30,format=yuv420p" -an \
    -c:v libx264 -preset veryfast -crf 21 -g 6 -movflags +faststart $OUT/$b.mp4
  echo "graded $b"
done
for f in $REF/media/photo/P*.jpg; do
  b=$(basename $f .jpg)
  [ -s $OUT/$b.jpg ] && [ $OUT/$b.jpg -nt $0 ] && continue
  ffmpeg -loglevel error -y -i $f -vf "scale='min(2800,iw)':-2,$G" -q:v 3 $OUT/$b.jpg
  echo "graded $b"
done
# shared film grain tile (monochrome noise, blended with overlay at 10% in the fx composition)
[ -s $OUT/grain.png ] || ffmpeg -loglevel error -y -f lavfi -i "color=c=gray:s=256x256,noise=alls=70:allf=u" -frames:v 1 $OUT/grain.png
