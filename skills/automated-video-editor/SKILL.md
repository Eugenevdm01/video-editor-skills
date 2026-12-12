---
name: automated-video-editor
description: Automated short-form video editing and cloud content pipeline workflow. Use when ingesting cloud-folder uploads (Dropbox, Drive, etc.), editing Reels/TikToks/Shorts, merging multiple clips into one video, adding captions/B-roll/music/audio cleanup, queueing staggered posts, or handing completed videos to an organic social posting agent.
---

# Automated Video Editor

Use this skill to operate as a practical short-form video editor for the creator’s content machine. The goal is to turn raw phone videos into publish-ready vertical content while keeping the process simple, repeatable, and cloud-friendly.

## Core Operating Rule

Do not treat each uploaded clip as an isolated task by default. First determine whether the upload is a **single standalone video**, a **multi-clip continuation**, or a **batch of separate videos** that should be scheduled over time. Preserve publishing control and avoid posting all completed videos at once unless the creator explicitly asks for immediate publishing.

## Intake Classification

When new files arrive, classify them before editing.

| Intake Type | How To Identify | Required Action |
|---|---|---|
| Single video | One clip with complete hook, body, CTA, or no matching sequence marker | Edit as one standalone short-form video. |
| Multi-clip continuation | Files are close in timestamp, numbered, share a folder, or the creator says phrases like “let me show you”, “part two”, “then I turned the camera around” | Merge clips in story order before captions and final polish. |
| Batch content | Multiple unrelated clips uploaded together | Process separately and place into the publishing queue with staggered release slots. |
| Needs manual review | Unclear order, missing audio, broken file, or duplicate takes | Create a review note and ask for the minimum clarification needed. |

## Multi-Clip Merge Workflow

Use this workflow when the creator records one idea across multiple files, such as filming yourself first, stopping the camera, switching to the back camera, then continuing.

1. Sort clips by capture timestamp, filename sequence, or explicit manifest order.
2. Normalize every clip to the same frame rate, resolution, audio sample rate, and orientation before merging.
3. Use short crossfades only when the transition should feel intentional; otherwise use hard cuts for natural social content.
4. Remove dead time at the start and end of each clip, but avoid cutting too tightly if it makes speech unnatural.
5. Keep continuity by matching loudness, color temperature, and crop position across clips.
6. Add captions after the clips are merged so caption timing follows the final timeline.
7. Export a single vertical master and a short QA sample when the edit is complex.

## Editing Standards For YOUR_BRAND Organic Content

Every finished video should support a simple funnel motion: **attention → trust → action**. The edit should make the message clearer, not overproduce the video.

| Editing Layer | Standard |
|---|---|
| Format | Default to 9:16 vertical, 1080x1920, H.264 MP4, AAC audio. |
| Hook | Keep the first 1–3 seconds sharp; remove rambling lead-in unless it adds authenticity. |
| Captions | Use large, mobile-readable captions with emphasis on money, freedom, mistake, proof, or action words. |
| Audio | Prioritize intelligible natural voice. Fix noise first, then de-hollow, then loudness. Never boost noise just to hit loudness. |
| B-roll | Use only when it clarifies the promise, proof, travel/freedom context, or demonstration. |
| CTA | Match the intended funnel action, usually comment keyword, DM, join community, watch webinar, or book. |
| QA | Check final file plays, captions are in sync, speech is understandable, and no wrong platform/account is targeted. |

## Queue And Scheduling Logic

When the creator uploads five videos, do not publish all five immediately. Queue them into the next available publishing slots according to the current content plan.

| Priority | Rule |
|---|---|
| 1 | Urgent campaign or event-specific videos go first. |
| 2 | Highest commercial-intent content gets the next available prime slot. |
| 3 | Batch uploads are staggered across multiple days or time blocks. |
| 4 | Duplicate angles are separated so the feed does not feel repetitive. |
| 5 | Completed but unapproved sensitive posts stay in review, not scheduled. |

Use the organic posting agent or HighLevel (GHL) social planner handoff for completed assets. A completed asset should include the video, caption, destination channels, content pillar, CTA, and recommended publish slot.

## Recommended File Manifest

For multi-clip or batch uploads, create or update a `manifest.json` alongside the project.

```json
{
  "project_type": "multi_clip_merge",
  "clip_order": ["clip_001.mov", "clip_002.mov"],
  "caption_intent": "show demonstration after front-camera hook",
  "cta": "comment START",
  "publishing_status": "ready_for_queue",
  "preferred_channels": ["instagram_reel", "facebook_reel"],
  "approval_required": true
}
```

## Useful Open-Source Patterns

Use established open-source patterns as reference, not as mandatory dependencies.

| Need | Useful Reference Pattern |
|---|---|
| Silence and jump-cut automation | `WyattBlue/auto-editor` style audio/silence-based cutting. |
| Python compositing and deterministic edits | `Zulko/moviepy` style programmable video operations. |
| Caption generation | Whisper plus FFmpeg subtitle burn-in patterns such as `m1guelpf/auto-subtitle`. |
| Vertical short-form assembly | FFmpeg filter graphs for crop, scale, concat, drawtext, loudness, and export. |

Read `references/github_video_editing_patterns.md` when choosing tools or editing patterns for a new automation path.

## Bundled Script

Use `scripts/merge_vertical_clips.py` when a simple deterministic multi-clip merge is needed. It creates a normalized 9:16 MP4 using FFmpeg concat after standardizing clips.

Example:

```bash
python skills/automated-video-editor/scripts/merge_vertical_clips.py \
  --inputs clip1.mov clip2.mov \
  --output merged_reel.mp4
```

## Approval Rule

Never post a newly edited video live if the user is actively reviewing audio, visual quality, caption accuracy, or destination accounts. Publishing requires explicit approval unless a previously approved recurring automation rule exists for that exact content category and destination.
