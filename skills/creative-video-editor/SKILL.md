---
name: creative-video-editor
description: "Creative planning layer for YOUR_BRAND short-form videos. Use before rendering when the creator asks for stronger B-roll, edit blueprints, pacing, transitions, visual storytelling, hook improvement, creative direction, or B-roll vault usage for Reels/shorts that will later hand off to the YOUR_BRAND video publisher."
---

# YOUR_BRAND Creative Video Editor

Use this skill as the **pre-render creative planning layer** for YOUR_BRAND short-form videos. It turns a raw transcript into a timestamped edit blueprint, matches approved B-roll assets, flags missing visuals, and then hands the approved plan to `video-publisher` for caption rendering, audio verification, approval packaging, and HighLevel (GHL) publishing.

## Non-Negotiable Audio Rule

**Never edit, enhance, normalize, compress, denoise, EQ, level, replace, or re-encode audio.** This skill is visual planning only. Any final render must preserve the creator’s original recorded mic audio unchanged by using the publisher workflow and verifying the source and final audio match.

If a requested visual edit would require changing the audio stream, stop and ask the creator before proceeding. Treat audio changes as blocked by default until the creator separately approves a fixed sound-editor workflow.

## Operating Boundary

This skill plans creative direction; it does not publish. After the creator approves the edit blueprint and any required B-roll choices, read and use `skills/video-publisher/SKILL.md` for rendering, approval package creation, original-audio verification, HighLevel dry-run, and scheduling.

| Responsibility | This Skill | Publisher Skill |
|---|---|---|
| Timed transcript interpretation | Yes | Input only |
| Timestamped edit blueprint | Yes | Uses as creative direction |
| B-roll vault creation and tagging | Yes | No |
| B-roll matching and gap report | Yes | No |
| Caption rendering | No | Yes |
| Original mic audio preservation and verification | Required policy | Executes and verifies |
| Approval package and HighLevel (GHL) posting | No | Yes |

## Core Workflow

1. **Create a project folder** under `~/` or the persistent video workspace. Store the source video, transcript, blueprint, B-roll match file, approval notes, and publisher handoff files together.
2. **Ingest and classify the source.** Determine whether it is a standalone video, multi-clip continuation, batch item, organic post, ad creative, webinar/challenge promo, proof clip, lifestyle clip, or CTA clip.
3. **Transcribe the video.** Use `faster-whisper (see pipeline/transcribe.py)` or an existing timed transcript. Save the transcript JSON in the project folder. Do not alter the audio.
4. **Generate the edit blueprint.** Run `generate_edit_blueprint.py` to create `edit_blueprint.json` with timestamped beats, beat roles, retention goals, visual treatments, transitions, B-roll needs, and caption emphasis.
5. **Prepare or update the B-roll vault.** If no vault exists, initialize it. If assets are available but not indexed, tag them into `broll_index.csv` before matching.
6. **Match B-roll to the blueprint.** Run `match_broll_to_blueprint.py` and review every beat marked `missing_required_broll`. Do not invent assets or use unapproved visuals.
7. **Create the approval checkpoint.** Show the creator the blueprint summary, recommended B-roll, missing B-roll gaps, and any creative risk before rendering. Ask for approval if the edit includes meaningful creative choices.
8. **Hand off to the publisher skill.** After blueprint approval, use the publisher skill to generate captions, render the video while copying original audio, verify the audio hash, prepare the approval package, and only publish after explicit approval.

## Script Usage

### Generate an Edit Blueprint

Use this after transcription and before any render.

```bash
python skills/creative-video-editor/scripts/generate_edit_blueprint.py \
  --transcript transcript.json \
  --output edit_blueprint.json \
  --project "YOUR_BRAND" \
  --platform "instagram_reels_facebook_reels" \
  --objective "lead_generation"
```

The output must be reviewed for message accuracy. The script creates a deterministic first pass, not a final creative judgment. Adjust the plan if the transcript has recognition errors, missing context, or a stronger hook/CTA is obvious.

### Initialize a B-Roll Vault

Use this once per asset library or whenever a clean vault is needed.

```bash
python skills/creative-video-editor/scripts/init_broll_vault.py \
  --vault ~/your_brand_broll_vault
```

Read `references/broll_vault_guide.md` before designing a new vault category strategy or onboarding a VA to tag assets.

### Tag a B-Roll Asset

Use this for each approved visual asset before it can be matched to a blueprint.

```bash
python skills/creative-video-editor/scripts/tag_broll_asset.py \
  --vault ~/your_brand_broll_vault \
  --asset ~/assets/highlevel_workflow_demo.mp4 \
  --category 03_product_screen_recordings \
  --asset-type screen_recording \
  --description "HighLevel workflow automation screen recording showing lead follow-up steps" \
  --tags "highlevel,workflow,automation,lead follow-up,funnel" \
  --emotional-trigger "simplicity" \
  --funnel-stage "mof" \
  --offer-context "HighLevel funnels" \
  --ideal-use "solution mechanism proof" \
  --orientation "vertical" \
  --rights-status "owned" \
  --paid-ads-safe "yes" \
  --copy
```

Use `--copy` when the source file should be copied into the vault category folder. Omit it when the asset is already stored in its final location.

### Match B-Roll to a Blueprint

Use this after the vault has tagged assets.

```bash
python skills/creative-video-editor/scripts/match_broll_to_blueprint.py \
  --blueprint edit_blueprint.json \
  --vault-index ~/your_brand_broll_vault/broll_index.csv \
  --output edit_blueprint_with_broll.json \
  --min-score 5 \
  --max-assets 3
```

Review the output before rendering. Any beat with `broll_status: missing_required_broll` must be handled by sourcing a visual asset, changing the beat to talking-head treatment, or explicitly flagging the gap in the approval note.

## Creative Decision Rules

Every visual choice must support the funnel motion: **attention → trust → action**. Use B-roll only when it clarifies the mechanism, proves the claim, intensifies the emotion, or resets attention.

| Moment Type | Preferred Edit Direction |
|---|---|
| Hook | Fast crop, proof flash, disruptive cutaway, or bold caption emphasis in the first 1–3 seconds. |
| Problem | Relatable pain-point visual, friction screenshot, empty calendar, confused laptop moment, or tight talking-head crop. |
| Solution | HighLevel screen recording, workflow visual, funnel map, checklist, or simple process overlay. |
| Proof | Testimonial, blurred result screenshot, bookings, community win, analytics, or client outcome. |
| Lifestyle | Travel/freedom B-roll, laptop lifestyle, behind-the-scenes business-building clip. |
| CTA | Clean CTA card or direct response overlay that matches the intended funnel action. |

Do not add B-roll because the video “needs movement.” Add it because it improves retention, clarity, proof, or conversion intent.

## Quality Gates

| Gate | Required Standard |
|---|---|
| Blueprint | `edit_blueprint.json` or `edit_blueprint_with_broll.json` must exist before rendering. |
| Message match | Hook, caption emphasis, CTA, and B-roll must match the offer and funnel destination. |
| B-roll source | B-roll must come from indexed, approved assets or be explicitly marked as missing. |
| Rights safety | Paid ad usage must only use assets marked paid-ads-safe or approved by the creator. |
| Visual relevance | Every insert must map to a beat role and retention goal. |
| Approval | Blueprint and B-roll choices require approval before a complex creative render. |
| Audio | Final publisher render must copy original mic audio unchanged and pass audio verification. |
| Handoff | Publisher handoff must include the approved blueprint, missing B-roll notes, CTA, target platforms, and audio policy. |

## When To Read References

| Reference | Read When |
|---|---|
| `references/edit_blueprint_schema.md` | Validating or manually editing blueprint JSON fields. |
| `references/broll_vault_guide.md` | Creating a new vault, tagging assets, defining VA tagging SOPs, or judging B-roll quality. |

## Standard Handoff To Publisher

After blueprint approval, prepare a short handoff note for the publisher workflow with these fields:

```json
{
  "approved_blueprint": "edit_blueprint_with_broll.json",
  "source_video": "source.mp4",
  "transcript_json": "transcript.json",
  "target_platforms": ["instagram_reels", "facebook_reels"],
  "cta": "comment START",
  "broll_gaps": [],
  "audio_policy": "preserve_original_mic_audio_no_audio_editing",
  "publisher_skill_required": "video-publisher"
}
```

Then follow `skills/video-publisher/SKILL.md`. Do not skip the publisher skill’s audio verification gate.
