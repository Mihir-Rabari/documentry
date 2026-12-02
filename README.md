# The $6.3 Billion Hack (Remy @RemyBriefs, film 3)

Fern-style calm documentary about the October 2022 BNB Chain bridge exploit, built with HyperFrames. Pipeline copied from `../ai-documentary-2` with a new look (see `script/STYLE.md`).

```
export PATH=/projects/sandbox/_ref/bin:$PATH HF_HOME=/projects/sandbox/_ref/hf MPLCONFIGDIR=/projects/sandbox/_ref/mpl
/projects/sandbox/_ref/venv/bin/python scripts/build_assets.py   # images, voice, shots, music, sfx, mix
python3 scripts/build_comp.py                                    # index.html + compositions/
npx -y hyperframes@0.9.100 lint && npx -y hyperframes@0.9.100 check
bash scripts/render_segments.sh 0 13                             # 30 s segments, then concat and mux
```

`spike/` holds the Three.js globe test and its contact sheet. Status: scaffold done, script and assets pending.
