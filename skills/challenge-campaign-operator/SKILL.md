---
name: challenge-campaign-operator
description: "Generic operator framework for running a paid multi-day online challenge or webinar campaign on Meta Ads: three-phase campaign architecture, creative and copy rules, landing-page checks, show-up sequence, split-test protocol, daily monitoring and reporting. Use when planning, launching, optimising or reporting a challenge funnel (the middle step between TOFU registration and the BOFU offer)."
---

# Challenge Campaign Operator (generic framework)

A challenge is a paid, low-ticket TOFU/MOFU event that converts cold audiences into attendees and then into buyers of a BOFU offer. This skill is the campaign operating manual. Pair it with `front-end-offer-strategist` (offer and economics), `challenge-presentation-builder` (the event itself), `creative-strategist` and `awareness-funnels-for-video` (creative by awareness stage), and `split-test-evaluator` (verdicts).

Everything account-specific (ad account ID, pixel, page, prices, dates, audiences) lives in YOUR config. Never commit credentials; keep tokens in environment variables.

## 0. Safety defaults

- Create campaigns, ad sets and ads **paused or as drafts**; the account owner approves before anything spends or publishes.
- Read-only analysis is always allowed; changes (budgets, status, new ads) need explicit approval.
- Never invent results, scarcity, testimonials or income claims.

## 1. Campaign architecture (three phases)

| Phase | Purpose | Audience | Creative stage (see `awareness-funnels-for-video`) |
|---|---|---|---|
| **1 Cold / prospecting** | Registrations from new people | Broad or interest / lookalike | Stage 1-3 videos; hook-led, problem and mechanism |
| **2 Warm / engaged** | Registrations from people who watched, engaged or visited | Video viewers, page and profile engagers, site visitors | Stage 3-4: proof, behind the scenes, who it is for |
| **3 Retarget / convert** | Fill the room and sell the offer | Registrants, checkout starts, no-shows, replay watchers | Stage 4-5: reminders, replay, offer, deadline |

Starting budget split (an assumption to test, not a benchmark): most budget on cold in the first week, shifting toward warm and retargeting as the audience pools fill in the final days. Keep budgets per ad set above what the algorithm needs to learn; do not edit a learning ad set daily.

## 2. Pre-launch checklist

1. Offer, price, dates (with timezone), platform, replay rules confirmed in writing.
2. Tracking: pixel and conversion events (Lead / registration, Purchase) verified, UTMs on every ad, CRM source field mapped.
3. Message match: ad promise = page headline = thank-you page = reminders (`funnel-message-match-auditor`).
4. Landing page: single CTA, mobile-first, speed OK, form short, consent wording, privacy link (`landing-page-cro-analyst`).
5. Creative: at least 3 distinct angles × 2-3 hooks each, vertical 9:16 and 4:5 (see `premium-reel-styles`), captions burned in.
6. Policy check: Meta ad standards (no personal-attribute targeting language, no unrealistic earnings claims, no before/after body claims).
7. Show-up automation ready: confirmation, reminder sequence, replay, no-show recovery.
8. Approval recorded for budgets and go-live.

## 3. Creative and copy rules

- One angle per ad; hook in the first 3 seconds; subtitles on; sound-off friendly.
- Copy skeleton: hook → problem or desire → the event's promise (what they will build or learn) → who it is for → date and time → one CTA. Use `ad-copywriter` frameworks by awareness level.
- Use real session dates and prices only from the live page.
- Rotate creative every 5-7 days or when frequency passes about 3 on cold audiences (rule of thumb).

## 4. Show-up sequence (registration to attendance)

Immediately: confirmation with calendar link → day-before reminder with the promise → 2-hour reminder → 15-minute reminder with joining link → replay within hours for no-shows → follow-up with offer for attendees and replay watchers. Messages are message-matched to the ad, short and personalised by what the person did (Kern's behavioural dynamic response).

## 5. Split-test protocol

- One variable at a time (hook, angle, format, audience, page headline).
- Predefine metric, minimum spend or sample, and duration before launch; never call a winner early on tiny samples.
- Verdicts via `split-test-evaluator`: winner / no difference / inconclusive. Document and roll the winner into the next round.

## 6. Daily monitoring (read-only unless approved)

Check: spend vs plan, cost per registration vs target, click-through rate, frequency, landing-page conversion, rejected ads, learning status, tracking health. Rules of thumb (replace with your numbers): investigate when cost per registration exceeds about 2.5× target after enough spend, when frequency is above about 3.5 on cold, or when click-through is high but page conversion is low (page or message-match problem, not creative).

Escalate: ad disapproval, tracking breakage, sudden spend spike, and policy warnings.

## 7. Economics

Use `front-end-offer-strategist` section on funnel economics: contribution per buyer = break-even CAC; compare cost per registration × registration-to-buyer rate chain against that break-even. Label every assumption; never reuse a benchmark that is not from your own account.

## 8. Report template

```
CHALLENGE REPORT  [dates]
Spend / registrations / cost per registration / attendance rate / buyers / revenue / blended CAC / ROAS
By phase and by angle: spend, results, cost, notes
Creative winners and losers (with hooks)
Page: visits → registrations → show-up → purchase rates
Issues and fixes
Decisions needed from the owner (budgets, creative approvals)
Next 3 actions
```
