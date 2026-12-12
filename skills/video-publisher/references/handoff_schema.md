# Organic Video Handoff Schema

Use `organic_agent_handoff.json` to make every video package machine-readable for approval, scheduling, and post-run reporting.

## Minimum JSON Shape

```json
{
  "job_id": "short-human-readable-job-name",
  "status": "pending_approval",
  "source_video": "absolute/path/or/source/url",
  "final_video": "absolute/path/to/final_original_audio.mp4",
  "public_video_url": "https://.../final.mp4",
  "audio_policy": {
    "default_rule": "preserve_original_mic_audio",
    "audio_edits_applied": false,
    "audio_codec_action": "copied_from_source",
    "verification_report": "absolute/path/to/audio_verification.json"
  },
  "caption": "Primary post caption text.",
  "hashtags": ["#YourBrand", "#YourTopic"],
  "targets": [
    {
      "platform": "facebook",
      "channel_filter": "YOUR_FACEBOOK_PAGE_NAME",
      "post_type": "reel",
      "status": "pending_approval"
    },
    {
      "platform": "instagram",
      "channel_filter": "YOUR_INSTAGRAM_HANDLE",
      "post_type": "reel",
      "status": "pending_approval"
    }
  ],
  "approval": {
    "approved_by": null,
    "approved_at": null,
    "approval_text": null
  },
  "publishing": {
    "submitted": false,
    "submitted_at": null,
    "scheduled_time_local": null,
    "results": []
  }
}
```

## Status Values

| Field | Valid Values |
|---|---|
| `status` | `draft`, `pending_approval`, `approved`, `scheduled`, `published`, `failed`, `do_not_publish` |
| `targets[].status` | `pending_approval`, `approved`, `scheduled`, `failed`, `skipped` |
| `audio_policy.audio_codec_action` | `copied_from_source`, `not_checked`, `requires_user_approval_to_reencode` |

## Confirmation Logging

After HighLevel accepts the post, update `publishing.results` with the platform, channel, status code, success flag, scheduled time, returned post ID, parent post ID, and response trace ID if available. Attach the live result JSON and a short `publishing_confirmation.md` report in the final message.
