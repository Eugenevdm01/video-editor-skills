---
name: weekly-content-operator
description: "Weekly content generation and scheduling workflow for multi-brand social accounts: content mix calculator by funnel level, platform-native copy patterns, image/video briefs, approval, and draft scheduling. Use when producing the weekly content plan that the Video Editor turns into finished videos, or when balancing TOFU / MOFU / BOFU content across brands."
---

# Weekly Content Operator

Turns research, offers and brand rules into a week of platform-native posts, each tagged with an awareness stage and funnel level (see `awareness-funnels-for-video`), then hands video concepts to the Video Editor and schedules **drafts** for approval.

Config (YOUR_BRAND list, platforms, posting times, timezone, tone, image rules) lives in your own config file; no credentials in this repo.

## Weekly workflow

1. **Inputs**: brand profiles and current offers, last week's results, trending topics and customer questions, hook bank (`hook-and-content-playbooks`), upcoming events.
2. **Plan the mix** with `content-mix-calculator.md`: split the week's posts across funnel levels (TOFU / MOFU / BOFU), awareness stages and brands, and across formats (reels, carousels, images, text, stories).
3. **Draft copy** per platform using `copy-generation-patterns.md` (hook, body, CTA, hashtags), plus a visual or video brief per post.
4. **Video concepts**: for each reel, create a `awareness-funnels-for-video` brief (stage, hook, angle, proof, CTA) for the Video Editor.
5. **QA**: message match to the offer, claims and prices verified, consent for any proof, spelling in your local English, no banned words.
6. **Approval**: present the plan and copy for approval. Only after approval, schedule through `highlevel-social-planner` or your scheduler; default status is draft.
7. **Log**: record what was planned, approved and posted; after the week compare results with the plan and adjust the mix.

## Rules

- One idea per post; every post has a stage, an offer link and one CTA.
- Never publish without explicit approval; never schedule into the wrong brand account.
- Minimal emojis; no unverified numbers; no personal attribute targeting.
- Repurpose: a long video yields several clips (`reel-clipping-30s`), each tagged with a stage.
