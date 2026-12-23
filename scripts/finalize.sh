#!/usr/bin/env bash
# Turn the raw HyperFrames render (crf 22, about 900 MB because of the film grain) into the YouTube deliverable
# renders/remy-reel-v4.mp4: H.264 crf 27 + AAC 256k from the master mix.
# The audio is taken from assets/audio/mix/master.wav (-14 LUFS) and passed through a 4x oversampled limiter at
# -2.4 dBFS so the AAC encode keeps true peak at or below -1.5 dBFS (a plain AAC encode measured -1.2 dBTP).
# usage: scripts/finalize.sh [renders/raw.mp4]
set -e
cd "$(dirname "$0")/.."
export PATH=${AIDOC_REF:-$(cd "$(dirname "$0")/../.." && pwd)/_ref}/bin:$PATH
RAW=${1:-renders/raw.mp4}
OUT=renders/remy-reel-v4.mp4
ffmpeg -v error -y -i "$RAW" -i assets/audio/mix/master.wav -map 0:v -map 1:a \
  -c:v libx264 -preset fast -crf 27 -pix_fmt yuv420p \
  -af "aresample=192000,alimiter=limit=0.76:attack=1:release=50:level=false,aresample=48000" \
  -c:a aac -b:a 256k -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of compact "$OUT"
ffmpeg -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"
md5sum "$OUT"
