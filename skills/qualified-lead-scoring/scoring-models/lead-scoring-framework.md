# Lead Scoring Framework

## Purpose
Assign a numerical score to each lead based on quality signals to identify the most valuable leads and optimize ad spend for downstream conversions.

---

## Scoring Model

### Demographic / Firmographic Signals (Max: 30 points)

| Signal | Criteria | Points |
|---|---|---|
| Job Title / Role | Decision-maker or entrepreneur | +10 |
| Income Level | Matches target customer profile | +10 |
| Location | Within target geography | +5 |
| Age Range | Within target demographic | +5 |

### Behavioral Signals (Max: 50 points)

| Signal | Criteria | Points |
|---|---|---|
| Booked a Call | Lead scheduled a discovery call | +20 |
| Showed Up to Call | Lead attended the scheduled call | +15 |
| Opened Follow-Up Emails | Opened 3+ emails in the sequence | +5 |
| Clicked Follow-Up Links | Clicked a link in a follow-up email | +5 |
| Visited Sales Page | Visited the sales or offer page | +5 |

### Intent Signals (Max: 20 points)

| Signal | Criteria | Points |
|---|---|---|
| Completed Full Form | Answered all qualifying questions | +10 |
| Provided Phone Number | Voluntarily provided a phone number | +5 |
| Replied to Message | Responded to an SMS or email | +5 |

---

## Lead Quality Tiers

| Score | Tier | Action |
|---|---|---|
| 70–100 | Hot Lead | Prioritize for immediate sales outreach. |
| 40–69 | Warm Lead | Nurture with targeted follow-up sequence. |
| 20–39 | Cool Lead | Add to long-term nurture sequence. |
| 0–19 | Cold Lead | Flag for review; may indicate poor ad targeting. |

---

## Source-to-Close Analysis

Track the following metrics by ad source (campaign, ad set, ad):

| Metric | Formula |
|---|---|
| Cost Per Qualified Lead (CPQL) | Total Spend ÷ Number of Qualified Leads |
| Qualified Lead Rate | Qualified Leads ÷ Total Leads × 100 |
| Booking Rate | Booked Calls ÷ Total Leads × 100 |
| Show-Up Rate | Attended Calls ÷ Booked Calls × 100 |
| Close Rate | Closed Deals ÷ Attended Calls × 100 |
| Revenue Per Lead | Total Revenue ÷ Total Leads |

---

## Optimization Rules
- If CPQL is high but close rate is also high, the campaign may still be profitable — do not pause based on CPL alone.
- If CPL is low but qualified lead rate is below 20%, investigate the ad targeting and creative for misalignment.
- Always optimize for Revenue Per Lead, not just Cost Per Lead.
