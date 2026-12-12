# YOUR_BRAND B-Roll Vault Guide

The B-roll vault is the visual asset system that turns the editor from a basic caption renderer into a real short-form creative editor. The vault should contain owned or approved footage, screenshots, proof assets, screen recordings, lifestyle clips, CTA cards, and branded inserts that can be matched to an edit blueprint.

## Vault Folder Structure

| Folder | Use Case | Example Assets |
|---|---|---|
| `01_talking_head_cutaways` | Extra face-to-camera angles and pauses. | Close-up reaction, side angle, walking-and-talking clip. |
| `02_lifestyle_travel_freedom` | Emotional outcome and aspiration. | Laptop lifestyle, travel clips, beach, coffee shop, family time. |
| `03_product_screen_recordings` | Showing the mechanism and system. | Funnel builder walkthroughs, CRM pipeline, workflow automation, booking calendar. |
| `04_community` | Community proof and belonging. | community feed, member wins, leaderboard, classroom view. |
| `05_webinar_challenge` | Event-specific promotion. | Webinar registration page, challenge countdown, Zoom/webinar setup, workbook. |
| `06_testimonials_proof_results` | Trust and proof. | Testimonials, Stripe/PayPal blur-safe screenshots, client messages, booked calls. |
| `07_money_business_income` | Commercial intent and value. | Business dashboards, revenue visuals, calculators, sales pipeline. |
| `08_problem_pain_points` | Relatable struggle. | Confused laptop user, empty calendar, messy desk, low traffic dashboard. |
| `09_process_frameworks` | Education and clarity. | Checklists, flow diagrams, offer stack, funnel map, step-by-step screens. |
| `10_brand_cta_cards` | Clear next action. | Comment trigger, register now, DM keyword, link-in-bio card. |
| `99_unsorted_to_tag` | Temporary holding area. | Assets waiting to be tagged. |

## Required Metadata Fields

Every asset must be added to `broll_index.csv` before the agent can use it in an edit.

| Field | Purpose |
|---|---|
| `asset_id` | Unique stable identifier. |
| `file_path` | Absolute or vault-relative file path. |
| `category` | One of the vault folders. |
| `asset_type` | `clip`, `screen_recording`, `screenshot`, `testimonial`, `cta_card`, `image`, or `other`. |
| `visual_description` | What is visible in the asset. |
| `tags` | Search tags used for matching. Use comma-separated values. |
| `emotional_trigger` | `freedom`, `proof`, `pain`, `simplicity`, `urgency`, `authority`, or similar. |
| `funnel_stage` | `tof`, `mof`, `bof`, `retention`, or `any`. |
| `offer_context` | Challenge, webinar, HighLevel, community platform, affiliate, high-ticket, workshop, etc. |
| `ideal_use` | Hook, proof, problem, solution, lifestyle, CTA, or context. |
| `orientation` | Vertical is preferred for Reels. |
| `duration_seconds` | Approximate length if video. |
| `rights_status` | `owned`, `licensed`, `stock`, `ai_generated`, or `unknown`. |
| `paid_ads_safe` | Whether it can be used in ads without risk. |
| `source` | Where it came from. |
| `notes` | Usage limits, blur requirements, or context. |

## B-Roll Matching Logic

B-roll should not be random decoration. Each insert must serve one of four jobs: clarify the mechanism, prove the claim, intensify the emotion, or reset attention.

| Transcript Signal | Recommended B-Roll |
|---|---|
| `system`, `process`, `automation`, `HighLevel`, `funnel` | HighLevel screen recording, workflow diagram, funnel map, checklist. |
| `freedom`, `travel`, `laptop`, `anywhere` | Lifestyle, travel, behind-the-scenes, laptop scene. |
| `result`, `proof`, `client`, `booked`, `sales`, `income` | Testimonial, analytics, bookings, blurred revenue screenshot. |
| `stuck`, `confused`, `problem`, `overwhelmed` | Pain-point visuals, empty calendar, messy desk, failed setup. |
| `comment`, `join`, `register`, `apply`, `DM` | CTA card or direct response overlay. |

## Asset Quality Rules

Use assets that are **visually relevant, fast to understand, and commercially safe**. Avoid low-quality stock that looks generic, visual clutter, screenshots with private data, or inserts that contradict the spoken message.

## Audio Rule

B-roll is a visual layer only. Do not use B-roll audio. Do not edit the source mic audio. Until the creator approves a fixed sound editor, all final videos must preserve the original mic audio unchanged.
