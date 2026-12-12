---
name: reel-clipping-30s
description: "Mine long talking-head footage (phone videos, Zoom/meeting recordings, webinars, podcasts) for as many self-contained ~30-second captioned Reels as possible: word-level transcription, sentence-boundary windows, hook/clarity/value scoring, de-overlap tiers, hand-review, styled 9:16 renders and QC. Use when asked for hundreds of short clips from existing footage."
---

# 30-Second Reel Clipping

Goal: the largest number of good, self-contained 25-35 second clips from all footage, each captioned and 1080x1920, rotating the three styles in `skills/premium-reel-styles`.

## Pipeline (all in `pipeline/reels30/`)

| Step | Script | Output |
|---|---|---|
| 1. Transcribe every source (incremental: finished files are skipped) | `transcribe_sources.py <folder>` | `tx/<key>.json` word timestamps |
| 2. Build the source index (size, rotation, words) | `build_sources.py` | `sources.json` |
| 3. Find and score windows | `find_segments.py` | `candidates.json` |
| 4. Shortlist, title, assign styles | `build_clips.py [--top N] [--hooks hooks.json]` | `clips.json` |
| 5. Render waves | `run_wave.py 1 40` | `rendered/*.mp4` + .srt |
| 6. QC | `qc.py` | `qc.json` |

## How candidates are found

1. A window starts at a sentence start (after . ? ! or a pause > 0.9 s) and ends at a sentence end.
2. Effective length (after trimming gaps > 0.55 s to ~0.25 s) must be 25-35 s, closest to 30 s wins.
3. Skip openers: connectives (and/but/because...), greetings, series intros (`skip_opener_regex`).
4. Score 0-10: **hook** (question, "you", numbers, strong words in the first 3 s), **clarity** (filler words, pace), **value** (topic keywords, concrete figures). Total = 0.4 hook + 0.3 clarity + 0.3 value.
5. De-overlap per source: **tier 1** overlaps nothing else by more than 45%; **tier 2** alternates overlap up to 72% but starts at least 8 s apart with a different opening line.
6. Hand review the shortlist. Drop clips with: on-screen or spoken URLs/keywords you must not show, unconfirmed claims, garbled transcript, incomplete endings, series intros.
7. Write a short hook title per clip (<= 7 words, the speaker's own point) in `hooks.json`.

## Edit template

1080x1920, 30 fps, H.264 + AAC. Original audio only cut at dead-air trims. Burned-in captions (2-4 words, active word in the style accent), hook title 0-2.7 s, slow push-in plus alternating punch-in per cut, progress bar, small brand mark, CTA end tag in the last 1.45 s. Styles rotate A, B, C by clip number. Fix mis-heard names in `brand-config.json → name_fixes`.

## Planning for hundreds

- A 60-minute recording gives roughly 40-60 windows. Prioritise long talking-head sources (meeting recordings, webinars, event talks).
- Group clips into 4-6 content pillars (`reels30.pillars`); spread them across the week; keep tier-2 siblings at least 14 days from their tier-1 clip.
- Top-scoring clips are your first ad-test pool.
- Keep a processed-files index so only new videos are indexed next time (`tx/` already acts as this).
- Hold everything as drafts until the account owner approves.

## Transcription note

CPU `int8` faster-whisper was found to produce garbled, non-deterministic text on a busy machine. The scripts default to `float32`; if you switch to `int8` for speed, spot-check the transcripts.
