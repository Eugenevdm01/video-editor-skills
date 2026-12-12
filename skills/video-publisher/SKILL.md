---
name: video-publisher
description: "Short-form video captioning, audio-preservation check, approval package and HighLevel (GoHighLevel) Social Planner scheduling workflow. Use to turn raw phone or mic-recorded videos into captioned Reels, prove the original audio was kept, prepare an approval package, and schedule approved posts to connected Facebook/Instagram channels."
---

# Video Publisher

Takes a finished or raw talking-head video through: transcript → captions → render → audio check → approval package → (only after approval) scheduled post.

Brand, channel and folder settings live in `brand-config.json` (copy `examples/brand-config.example.json`). Never hard-code them in scripts.

## Default audio rule (you can change it, but decide deliberately)

Preserve the original recorded mic audio: no enhancement, denoise, normalisation, compression, EQ, levelling, music or re-encode. Render with `-c:a copy` where the container allows it and prove it with `verify_audio_stream.py`. If the container cannot copy the stream, stop and decide before re-encoding. If you want a different audio policy (e.g. loudness normalisation), write it into your brand config and your own checklist so every video follows the same rule.

## Hold-for-approval rule

Nothing is scheduled or published until the account owner explicitly approves the final asset. Prepare drafts and an approval package first. `social_planner.hold_for_approval` in the config defaults to `true`.

## Workflow

1. Create one job folder per video (source, transcript, captions, renders, handoff JSON, results).
2. Probe with `ffprobe` (duration, size, orientation, fps, audio codec).
3. Transcribe: `python pipeline/transcribe.py <video> <workdir>` (faster-whisper). Fix obvious recognition errors (names, brands).
4. Simple captions: `scripts/create_ass_captions.py` (plain white captions). For styled captions use the premium pipeline (`skills/premium-reel-styles`).
5. Render: `scripts/render_captioned_reel_copy_audio.py` (9:16, burned-in captions, audio stream copied).
6. Verify audio: `scripts/verify_audio_stream.py --source ... --edited ...` → hashes must match.
7. Write the handoff JSON (`references/handoff_schema.md`) and the approval package (`templates/approval_package_template.md`).
8. Wait for explicit approval from the account owner.
9. Upload the approved MP4 to a public URL (HighLevel needs a public media URL).
10. Dry-run: `scripts/publish_highlevel_reel.py --target "<channel name>" ...` confirms the channels and payload.
11. Schedule with `--live` only after approval, at least 60 minutes in the future.
12. Save the result JSON and a short confirmation (channel, platform, time, post IDs).

## Commands

```bash
python skills/video-publisher/scripts/create_ass_captions.py --transcript-json transcription.json --ass-out captions.ass --text-out transcript_clean.txt
python skills/video-publisher/scripts/render_captioned_reel_copy_audio.py --source source.mp4 --captions captions.ass --out final.mp4 --report render_report.json
python skills/video-publisher/scripts/verify_audio_stream.py --source source.mp4 --edited final.mp4 --out audio_verification.json
export GHL_KEY=...  GHL_LOC_ID=YOUR_LOCATION_ID  GHL_USER_ID=YOUR_GHL_USER_ID      # never commit these
python skills/video-publisher/scripts/publish_highlevel_reel.py --video-url "https://your-host/final.mp4" --handoff-json handoff.json --target "YOUR_FACEBOOK_PAGE_NAME" --target "YOUR_INSTAGRAM_HANDLE" --minutes-ahead 60 --out dry_run.json
# add --live ONLY after the owner approves
```

## Quality gates

| Gate | Standard |
|---|---|
| Audio | Source and final audio hashes match (or your documented audio policy was applied). |
| Captions | Readable on a phone; away from the face and the CTA area; every spoken word as said. |
| On-screen text | No URLs, comment keywords or claims you have not confirmed are live/true. |
| Approval | No live scheduling without explicit approval of the final attached asset. |
| Targeting | Dry-run confirms exact channels; never post to channels that were not requested. |
| Confirmation | Report status, scheduled time, platform, channel and result files. |

## Bundled resources

| File | Purpose |
|---|---|
| scripts/create_ass_captions.py | Timed transcript JSON → ASS captions + clean text |
| scripts/render_captioned_reel_copy_audio.py | 1080x1920 captioned render with audio copied |
| scripts/verify_audio_stream.py | MD5 compare of source vs edited audio |
| scripts/publish_highlevel_reel.py | Dry-run / schedule Reels via HighLevel Social Planner |
| references/workflow_checklist.md | Operational checklist |
| references/handoff_schema.md | Handoff JSON structure |
| templates/approval_package_template.md | Approval package template |
