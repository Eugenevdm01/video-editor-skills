# HighLevel Social Planner API reference

Base URL: `https://services.leadconnectorhq.com/social-media-posting`

Headers on every request:
```
Authorization: Bearer <GHL_KEY>
Version: 2021-07-28
Content-Type: application/json
```

## Endpoints

### GET /{locationId}/accounts
Connected social accounts. Per account: `id`, `name`, `platform` (facebook, instagram, tiktok, pinterest, youtube, linkedin, twitter, gmb), `type`, `status`/`expire`.

### POST /{locationId}/posts
Required: `accountIds[]`, `type` (post | story | reel), `userId`, `status` (draft | scheduled | published), `scheduleDate` (future UTC ISO-8601 when scheduled).
Optional: `summary` (caption), `media[]` ({url, type}), `createdBy`, `followUpComment`, `tiktokPostDetails`, `pinterestPostDetails`.

```json
{
  "accountIds": ["ACCOUNT_ID"],
  "type": "reel",
  "userId": "YOUR_GHL_USER_ID",
  "status": "scheduled",
  "scheduleDate": "2027-01-01T10:00:00Z",
  "summary": "Caption text #hashtags",
  "media": [{"url": "https://cdn.example.com/video.mp4", "type": "video/mp4"}]
}
```

Constraints: stories take no caption on Instagram/Facebook; reels need exactly one video; Facebook/LinkedIn need content or media; TikTok needs `privacyLevel`.

### GET https://services.leadconnectorhq.com/users/?locationId={locationId}
Lists users; use `id` as `userId`.

## Your channels (fill in privately, do not commit)

| Account name | Platform | Account ID |
|---|---|---|
| YOUR_FACEBOOK_PAGE_NAME | Facebook page | (from the accounts endpoint) |
| YOUR_INSTAGRAM_HANDLE | Instagram | (from the accounts endpoint) |
