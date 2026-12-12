# YOUR_BRAND Video Publishing Workflow Checklist

Use this checklist for every short-form YOUR_BRAND video job that goes from raw video to captioned Reel and HighLevel publishing.

## Non-Negotiable Audio Rule

Preserve the original recorded mic audio by default. Do not enhance, clean, normalize, compress, replace, denoise, EQ, level, or re-encode audio unless the creator explicitly asks for audio work on that specific video.

When exporting with `ffmpeg`, prefer copying audio with `-c:a copy` whenever the output container supports the source audio codec. If copying is not technically possible, stop and ask before re-encoding.

## Sequential Workflow

| Step | Action | Quality Gate |
|---|---|---|
| 1 | Retrieve the raw video into a job folder. | Source file path, duration, resolution, orientation, audio codec, and audio stream details are recorded. |
| 2 | Transcribe the video. | Timed transcript exists and obvious speech-recognition errors are corrected before final captions. |
| 3 | Generate styled captions. | Captions are readable on mobile, lower-third aligned, and do not cover the speaker’s face or CTA-critical visuals. |
| 4 | Render the social-ready Reel. | Video may be cropped/resized/formatted, but audio must be copied from the original. |
| 5 | Verify audio preservation. | `verify_audio_stream.py` must show matching source and edited audio MD5 hashes when the user required original audio. |
| 6 | Create approval package. | Include final video, caption, hashtags, target channels, scheduled time, and audio-preservation proof. |
| 7 | Wait for explicit approval. | Do not publish or schedule until the creator clearly says to post, publish, schedule, or approve. |
| 8 | Upload the approved MP4 for HighLevel ingestion. | A public MP4 URL is available and points to the corrected final asset. |
| 9 | Run a HighLevel dry-run. | Confirm target channels are correct; avoid posting to unrelated connected accounts. |
| 10 | Submit live schedule. | Use at least a 60-minute future buffer unless the platform supports immediate publishing reliably. |
| 11 | Save confirmation. | Record channel, platform, status, scheduled time, post ID, parent post ID, trace ID, and caption used. |

## Default Targeting for This Workflow

Targets come from your brand-config.json (social_planner.targets), for example one Facebook page and one Instagram account. Confirm the targets from the handoff or the request every time, because connected accounts change.

## Recommended File Layout

Use one job folder per asset:

```text
job_name/
├── source.mov
├── probe.json
├── transcription.json
├── captions.ass
├── transcript_clean.txt
├── final_original_audio.mp4
├── audio_verification.json
├── organic_agent_handoff.json
├── approval_package.md
├── highlevel_dry_run_result.json
├── highlevel_live_result.json
└── publishing_confirmation.md
```

## Global Sound Policy Update

By default, **all videos must preserve the original recorded sound exactly as captured** unless you deliberately choose a different audio policy. Do not use audio enhancement, denoise, normalization, compression, EQ, leveling, replacement music, voice cleanup, or audio re-encoding as part of the default video workflow. If a render fails because the source audio cannot be copied into the delivery container, stop and ask the creator before proceeding.

| Check | Required Action |
|---|---|
| Source audio | Keep the original mic audio stream as the master audio. |
| Render command | Use `-c:a copy` and avoid all audio filters. |
| Verification | Run audio hash verification and save the report. |
| Failure case | If hashes do not match, do not publish; re-render or ask the creator. |
| Future exception | Only test sound editing if the creator specifically asks to fix the sound editor. |

