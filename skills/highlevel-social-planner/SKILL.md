---
name: highlevel-social-planner
description: "Post and schedule content to connected social channels via the HighLevel (GoHighLevel, also white-labelled) Social Planner API. Use when scheduling organic posts or Reels, running test posts, or automating weekly content distribution to Facebook, Instagram, TikTok, YouTube, LinkedIn, Pinterest and X."
---

# HighLevel Social Planner

Schedule posts to the channels connected in your HighLevel sub-account (or its white-label) from a script or an agent.

## Configuration (never commit real values)

| Setting | Where | Notes |
|---|---|---|
| `GHL_KEY` | environment variable | Private Integration token with scopes `socialplanner/post.write`, `socialplanner/post.readonly`, `socialplanner/account.readonly`, `socialplanner/oauth.readonly` |
| `GHL_LOC_ID` | environment variable | Your sub-account location ID: `YOUR_LOCATION_ID` |
| `GHL_USER_ID` | environment variable | The posting user's ID (`GET /users/?locationId=...`): `YOUR_GHL_USER_ID` |
| Sub-account | brand-config.json → `social_planner.subaccount_name` | `YOUR_GHL_SUBACCOUNT`. Always confirm you are in the right sub-account before posting |

If you use an agent with a HighLevel connector/MCP, you can use that instead of raw API calls; the payload rules below still apply.

## Safety rules

1. Dry-run first (`--dry-run`) and read the channel list.
2. Only post to the sub-account and channels you intended. Never post to unrelated sub-accounts.
3. Hold posts for the account owner's approval unless a standing rule says otherwise. Create drafts (`status: draft`) when you only need to prepare.
4. HighLevel needs a **public** media URL for video and images.
5. `scheduleDate` must be a future UTC ISO-8601 time (keep at least 60 minutes ahead for video).

## Usage

```bash
export GHL_KEY=...; export GHL_LOC_ID=YOUR_LOCATION_ID; export GHL_USER_ID=YOUR_GHL_USER_ID
python skills/highlevel-social-planner/scripts/post_to_highlevel.py --caption "Test" --dry-run
python skills/highlevel-social-planner/scripts/post_to_highlevel.py --caption "Your caption #tag" --image-url "https://cdn.example.com/image.jpg" --minutes-ahead 60 --type post
```

To post to a subset of channels, import `get_active_accounts` / `post_to_channel` from the script and filter by account name.

## Platform rules

| Platform | Caption | Image | Video | Notes |
|---|---|---|---|---|
| Facebook | yes | yes | yes | content or media required |
| Instagram | yes (feed) | yes | yes | no caption for stories |
| TikTok | yes | no | yes | needs `tiktokPostDetails.privacyLevel` (script adds it) |
| Pinterest | yes | yes | no | add `pinterestPostDetails.title` |
| YouTube | yes | no | yes | video required |
| LinkedIn / X | yes | yes | yes | tokens expire; reconnect in HighLevel |

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| 401 | key missing scopes | regenerate the Private Integration with the social scopes |
| 0 channels | response parsing / expired tokens | accounts are under `results.accounts`; reconnect expired ones |
| 422 | missing `type`, `userId` or `accountIds` | include all three |
| TikTok 422 | no `privacyLevel` | add `tiktokPostDetails` |

See `references/api-reference.md`.
