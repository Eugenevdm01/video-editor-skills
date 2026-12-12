---
name: high-converting-landing-page-builder
description: "Workflow for rebuilding or creating a high-converting landing page for an event, challenge, webinar, lead magnet or low-ticket offer: extract content, research, design, build, message-match copy, conversion features, and export to a funnel platform (GoHighLevel / HighLevel or similar) as static HTML. Use when the destination of a TOFU or BOFU video needs a page that matches the video's promise."
---

# High-Converting Landing Page Builder

Build the destination that a video, ad or DM sends people to. The page headline must match the hook and CTA of the video that drives to it (`awareness-funnels-for-video`, `funnel-message-match-auditor`). Audit finished pages with `landing-page-cro-analyst`.

## Phase 1: Extract existing content
From the existing page or brief collect: headline, subheadline, event details (dates, times, format, price), what is included or the agenda, testimonials (with consent), guarantee text, CTA text and destination, and any social-proof numbers. Save to a local markdown file first. Mark unverified items `[CONFIRM]`.

## Phase 2: Research
1. **Market context**: the audience's current pain points in their own words (reviews, comments, support questions).
2. **Copy psychology**: power words, objection-handling, cost-of-inaction closing, matched to the awareness stage of the traffic (cold traffic needs more education; warm traffic needs proof and terms).
3. **Page structure**: proven section order for event / challenge / lead-magnet pages. See `references/conversion-research.md`, `references/page-sections.md` and `references/copy-frameworks.md`.

## Phase 3: Design
- Choose a palette and type pairing from YOUR_BRAND guidelines; high contrast, mobile-first, one primary CTA colour.
- Avoid generic templates (purple gradients, one-font, centred-only, excessive rounding).
- Produce hero imagery or use real photography (consented).

## Phase 4: Build
Build every section in order (see `references/page-sections.md`). Recommended conversion features, each used only if truthful:

| Feature | Notes |
|---|---|
| Scroll progress bar | Subtle, brand colour |
| Sticky header with CTA | Appears after about 400 px scroll |
| Countdown timer | Only to a **real** date or deadline |
| Seat / stock indicator | Only when it reflects real inventory; never fabricate "142/200 claimed" |
| Exit-intent prompt | Desktop only; offer the lead magnet or reminder |
| Interactive calculator (optional) | Clearly labelled illustrative; no income promises |

### CTA copy
First-person and specific: "Yes, save my seat →" beats "Submit" or "Reserve". One CTA action per page.

### Price anchoring
Anchor against a real, familiar comparison or a genuine previous price; never a fake "original price".

## Phase 5: Copy optimisation
1. Headline names the outcome and removes objection #1 ("even if you have never...") without over-promising.
2. Pain points in the audience's raw, specific language.
3. Objection-crusher section: surface the real reasons people do not buy and answer each.
4. Guarantee: state only a guarantee that exists, with exact terms.
5. Close with honest consequence-of-inaction copy.
6. Match the page's promise to the ad, video and thank-you page (message match).

## Phase 6: Export to a funnel platform (HighLevel / GoHighLevel or similar)
Custom-code blocks in funnel builders usually do **not** execute bundled React apps, so the page renders blank. Export as pure static HTML + CSS + vanilla JS (single self-contained file) and paste it into a Custom HTML/JS element, or host the app on your own domain and redirect the funnel step to it. See `references/ghl-export.md`. This repo does not ship an export script: write a small build step that inlines your CSS/JS into one HTML file, or rebuild the page in plain HTML.

## Phase 7: Live chat (optional)
Add a chat widget from your chosen provider before the closing body tag, with its own property and widget IDs from your dashboard (never commit them).

## Delivery checklist
- [ ] Headline, hook and CTA match the traffic source
- [ ] Every feature (countdown, scarcity, price, guarantee, testimonials) is real and consented
- [ ] CTA first-person, single action
- [ ] Objection-crusher section present
- [ ] Mobile-first, fast, tested in the funnel platform (renders correctly, not blank)
- [ ] Privacy and consent wording, tracking (pixel, UTMs) verified
- [ ] Nothing published without the owner's approval
