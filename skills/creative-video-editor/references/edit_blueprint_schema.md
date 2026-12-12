# Edit Blueprint Schema

The edit blueprint is the creative planning layer for YOUR_BRAND short-form videos. It must be created before rendering and before handing the video to the publisher skill.

## Required JSON Structure

| Field | Type | Purpose |
|---|---:|---|
| `project` | string | Usually `YOUR_BRAND`. |
| `platform` | string | Target platform or placement, such as `instagram_reels_facebook_reels`. |
| `objective` | string | Editing objective, such as `lead_generation`, `challenge_promo`, `webinar_registration`, or `authority_content`. |
| `audio_policy` | string | Must state `preserve_original_mic_audio_no_audio_editing`. |
| `render_boundary` | string | States that this skill plans visuals only and does not modify audio. |
| `quality_gates` | array | Required checks before render and publishing handoff. |
| `beats` | array | Timestamped beat objects. |

## Beat Object

Each beat should represent a short message unit. For short-form social content, a beat should normally be 1.5–3.0 seconds where possible. Longer transcript segments can remain longer if the source transcription is coarse, but the editor note should recommend a pattern interrupt.

| Field | Type | Purpose |
|---|---:|---|
| `beat_id` | string | Sequential ID such as `beat_001`. |
| `start` | number | Start timestamp in seconds. |
| `end` | number | End timestamp in seconds. |
| `duration` | number | Beat duration in seconds. |
| `transcript` | string | Spoken words during the beat. |
| `beat_role` | string | One of `hook`, `problem`, `solution`, `proof`, `lifestyle`, `cta`, or `context`. |
| `retention_goal` | string | Why this moment exists in the edit. |
| `visual_treatment` | string | Direction for talking-head crop, B-roll, PIP, screen insert, or CTA frame. |
| `transition` | string | Suggested transition style. |
| `broll_need` | object | Whether B-roll is required, preferred asset types, and search tags. |
| `caption_emphasis` | array | Words that captions may emphasize visually. |
| `editor_note` | string | Practical editing instruction. |
| `matched_broll_assets` | array | Added after matching against the B-roll vault. |
| `broll_status` | string | One of `matched`, `missing_required_broll`, or `not_required`. |

## Beat Role Rules

| Beat Role | When To Use | Preferred Visual Treatment |
|---|---|---|
| `hook` | The first line or any curiosity-driving statement. | Fast punch-in, strong opening caption, proof flash, or disruptive cutaway. |
| `problem` | Pain, confusion, stuck state, or common mistake. | B-roll that shows friction, overwhelm, failed setup, or relatable struggle. |
| `solution` | Mechanism, framework, system, HighLevel, community platform, funnel, process. | PIP, screen recording, process overlay, checklist, or funnel map. |
| `proof` | Results, testimonials, income, booked calls, client proof. | Screenshot, analytics screen, testimonial clip, or proof montage. |
| `lifestyle` | Freedom, travel, time, family, location independence. | Lifestyle B-roll, laptop scene, travel clip, or behind-the-scenes footage. |
| `cta` | Comment, register, apply, DM, follow, book, join. | Clean CTA visual, trigger-word overlay, or branded end frame. |
| `context` | Supporting explanation. | Subtle crop, punch-in, or optional clarifying B-roll. |

## Non-Negotiable Audio Rule

This schema is for visual planning only. The blueprint must not include any instruction to clean, enhance, normalize, compress, denoise, EQ, replace, or re-encode audio. Audio handling belongs to the publisher/render skill, where the current default is to copy the original mic audio unchanged.
