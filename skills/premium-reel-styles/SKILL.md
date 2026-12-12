---
name: premium-reel-styles
description: "Edit talking-head phone videos into premium short-form Reels with three rotating style presets (A Premium Gold, B Clean Minimal, C Bold Energetic): dead-air cuts, burned-in captions, animated hook title, punch-in zooms, callouts, split-screen cards, b-roll, progress bar, 9:16 and 4:5 exports and an automated QC report. Use when asked to edit, caption or restyle a raw video for Reels/TikTok/Shorts."
---

# Premium Reel Styles

A repeatable, config-driven edit pipeline in `pipeline/`. Brand name, accent colours, fonts, CTA and folders come from `brand-config.json`.

## The three presets (rotate them so a feed or ad set does not look repetitive)

| Style | Look | Captions | Motion |
|---|---|---|---|
| **A: Premium Gold** | black / gold / white, warm filmic grade, light vignette, gold underline on the hook, grid background for list sections with the speaker cut out | Inter Tight Black, UPPERCASE, 2-3 words, active word in the accent colour | alternating ~5% punch-ins on every jump cut, 6-frame cross-dissolves |
| **B: Clean Minimal** | off-white dotted panel, white cards, blue accent, neutral lifted grade, no vignette | Plus Jakarta Sans ExtraBold, sentence case, dark text in white boxes, active word in the accent | split-screen layout (cards on top, speaker below), clean horizontal wipes, gentle pushes only |
| **C: Bold Energetic** | high contrast, saturated, strong vignette, red slab cards | Anton, UPPERCASE, kinetic: words appear one at a time, newest word pops in the accent | fast ~12% punch-ins on cuts, 14-16% emphasis punches, zoom-punch transitions with a 2-frame light dip |

Accent colours, names and fonts are editable in `brand-config.json → styles` / `fonts`.

## One-command run

```bash
python pipeline/run_job.py --src raw/my_video.mov --workdir workspace/work/my_video --title "My Video Title" --style A
```

Steps: `transcribe → init → prep → render → finish`. For a polished result, stop after `prep`, then:

1. `python pipeline/show_words.py <workdir>` to see word indexes; fix mis-heard words via `fixes` in `job.json`.
2. Add events to `job.json` (callouts, cards, b-roll, photos, zooms, CTA, outro). Format: `docs/JOB_FORMAT.md`; example: `examples/job.example.json`.
3. `python pipeline/run_job.py ... --steps prep,render,finish`.

## What each script does

| Script | Job |
|---|---|
| transcribe.py | audio16k.wav + word-level transcription (faster-whisper) |
| prep_cuts.py | finds pauses > 0.28 s, cuts them frame-aligned with 15 ms audio fades, writes base_cut.mov, cut.json, styled ASS captions and an SRT |
| render_premium.py | frame-by-frame compositor (OpenCV + Pillow + MediaPipe person cut-out): grade, zooms, hook title, cards, callouts, b-roll, photos, progress bar. Video only |
| finish_premium.py | muxes the **untouched cut audio**, burns captions, exports 9:16 MASTER and 4:5, runs QC, writes notes.md and stills, stages the files |

## Rules the pipeline follows (keep them in your own edits)

- Preserve the speaker's words and meaning. Cuts remove dead air and false starts only.
- Audio is only cut and faded at the joins. No gain, EQ, music or denoise unless you choose to.
- QC must pass before delivery: 1080x1920 and 1080x1350, video/audio length match, no black or frozen frames, no caption overlaps, audio correlation vs the source > 0.999 and RMS ratio about 1.
- Do not put URLs or comment keywords on screen until your automation is live. End with your CTA from the config (`cta_text`).
- Do not invent figures. Anything claim-like goes into the `flags` list in `job.json` so a human checks it before posting.
- Real footage and photos beat stock; label event photos with their event/place.

## Requirements

Python 3.10+, ffmpeg/ffprobe, `pip install -r requirements.txt`, the fonts in `fonts/` (see README), and the MediaPipe selfie segmenter model for the layout cut-out (only needed for `layout` events).
