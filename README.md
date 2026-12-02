# The $6.3 Billion Hack (Remy @RemyBriefs, film 3)

Fern-style calm documentary about the October 2022 BNB Chain bridge exploit, built with HyperFrames. Pipeline copied from `../ai-documentary-2` with a new look (see `script/STYLE.md`).

```
export PATH=/projects/sandbox/_ref/bin:$PATH HF_HOME=/projects/sandbox/_ref/hf MPLCONFIGDIR=/projects/sandbox/_ref/mpl
/projects/sandbox/_ref/venv/bin/python scripts/build_assets.py   # images, voice, shots, music, sfx, mix
python3 scripts/build_comp.py                                    # index.html + compositions/
npx -y hyperframes@0.9.100 lint && npx -y hyperframes@0.9.100 check
npx -y hyperframes@0.9.100 render --crf 22 --workers 4 -o renders/remy-binance-heist.mp4   # about 11 min, one call
ffmpeg -i renders/remy-binance-heist.mp4 -c:v libx264 -preset fast -crf 27 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart renders/final.mp4   # grain makes the raw render ~900 MB
```

`spike/` holds the Three.js globe test and its contact sheet. Status: audio, visuals and render done (438 s, 1920x1080, 30 fps, -15 LUFS). No third-party images are used. Fact-check pass is FEAT-004.
