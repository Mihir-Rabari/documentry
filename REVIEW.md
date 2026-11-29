# REVIEW

## Gates (all run on the final composition)

- `hyperframes lint`: 0 errors, 45 warnings (file size, timed-element density, minimum hold for kinetic text that is repeated texture).
- `hyperframes check`: passed, 0 errors in lint, runtime, layout, motion, contrast, craft and audio. Warnings remain (small credit text under 28 px, repeated texture lines flagged as unread).
- Motion metric (`scripts/motion_metric.py`, 415 snapshots at 1 s, caption lane and timecode masked): min frame diff 2.20, median 20.2, no 2 s window under threshold 1.2.
- Captions: `script/captions.srt` has 164 cues covering all 944 narrated words. The on-screen caption track highlights each word as it is spoken. Contact sheets of all 120 shots show the caption pill on every frame sampled.
- Final render: 1920x1080, 30 fps, 415.08 s, H.264 plus AAC, 12451 video frames, integrated loudness -15.0 LUFS (ebur128 on the mp4). md5 `0f3e265e3e7ecbc3450477c4afa93aba` (mp4 not committed).
- Mix QA (earlier feature): no stretch longer than 0.5 s of the music and sfx bed below -50 dBFS, true peak -1.5 dB.

## Defects found by looking, and fixed

- Chart axis label "0" overlapped the first x-axis label on line charts (S030, S076, S106, S113). The y label now sits left of the axis.
- `check` reported text occluded or overlapping at entry transitions and for clipped digit strips and scrolling chips (S023, S052, S103). These are intended layering and are now marked `data-layout-allow-occlusion`.
- `render_segments.sh` still had the old film's end time. It now ends at 415.08 s.

## Known gaps

- Audio was judged by measurement only (loudness, peak, gap checks). Nobody listened to the voice, music or sfx.
- All 120 shots were viewed in contact sheets at one moment each (about 1 s into the shot). Frames in between were checked by the motion metric and layout check, not by eye.
- The credits shot lists photo credits in small monospace text that scrolls or is cropped; full credits are in `script/CREDITS.md` and the description.
- Small credit lines (21 px) are below the 28 px type floor by design.
- IEA, LBNL and EIA pages returned 403, so those figures are cited through secondary sources and marked in `script/SOURCES.md`.
- Chart lines for DRAM price, chip capacity and agent use are trend or illustrative paths between sourced points, and are labelled as such on screen.
- No data-hall photo was found; other slots replaced it.
