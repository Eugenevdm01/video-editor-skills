# Video Editor Skills Kit

A complete, brand-neutral toolkit: marketing strategy skills (stages of awareness, TOFU / BOFU offers, hooks and content creation) plus editing skills for turning raw phone / talking-head videos into **captioned, styled short-form Reels**, mining long footage for **hundreds of 30-second clips**, and (optionally) **scheduling the finished posts in HighLevel / GoHighLevel**. It ships as:

- **Agent skills** (`skills/`): instructions + helper scripts you can load into Grok Bot, Cursor, Claude or any agent that reads `SKILL.md` folders.
- **A Python/FFmpeg pipeline** (`pipeline/`): transcription, dead-air cutting, 3 rotating caption/motion styles, 9:16 + 4:5 export, QC and 30-second reel clipping.
- **Examples** (`examples/`): a placeholder brand config and a sample job file.

Nothing in this repo contains anyone's footage, transcripts, credentials or account IDs. You plug in your own.

## What's included

**20 skills** in two groups: the *content strategy* skills (who the video is for, what it offers, how it hooks) and the *editing and publishing* skills (how it is cut, captioned, exported and scheduled). Everything is brand-neutral; fill in the YOUR_* placeholders with your own facts.

### A. Awareness, funnels, TOFU / BOFU offers and content creation

| Skill (SKILL.md folder) | What it does |
|---|---|
| `awareness-funnels-for-video` | **Start here.** Bridge skill: the 5 stages of awareness (Unaware, Problem Aware, Solution Aware, Product Aware, Most Aware) and TOFU / MOFU / BOFU mapped to the video's hook, length, style (A/B/C), on-screen text, proof and CTA, with a video brief template and checks |
| `front-end-offer-strategist` | Create TOFU and BOFU offers: lead magnets, SLO / tripwire, stopper offers, value ladder, funnel economics, stages-of-awareness messaging, 7-step process, templates |
| `hook-and-content-playbooks` | Hook formulas and templates by awareness stage, creator-voice matrix, content categories and rules for a hook bank |
| `creative-strategist` | Turn campaign goals into creative briefs and test matrices by funnel stage |
| `ad-copywriter` | Ad primary text, headlines and CTAs by awareness level, with copy frameworks |
| `funnel-message-match-auditor` | Check that ad, video, landing page, form and follow-up say the same thing |
| `high-converting-landing-page-builder` | Build the page a video or ad sends people to (section order, copy frameworks, static export for funnel platforms) |
| `landing-page-cro-analyst` | Audit page structure and conversion; A/B test ideas |
| `weekly-content-operator` | Weekly content plan: mix by funnel level and stage, platform copy patterns, draft scheduling |
| `challenge-campaign-operator` | Paid multi-day challenge / webinar campaign framework: phases, show-up sequence, monitoring, report |
| `challenge-presentation-builder` | Challenge / webinar decks: Big Domino, three secrets, offer stack, slide-by-slide script |
| `sales-script-playbook` | Bottom-of-funnel sales conversation: offer playbook, script audit, objections |
| `qualified-lead-scoring` | Score leads by quality to judge TOFU lead sources and campaign ROI |
| `split-test-evaluator` | Fair verdicts on ad, hook, style and page tests |

### B. Editing, clipping and publishing

| Skill (SKILL.md folder) | What it does |
|---|---|
| `premium-reel-styles` | Edit a raw video into a premium Reel with Style A (Premium Gold), B (Clean Minimal) or C (Bold Energetic): cuts, captions, hook title, zooms, cards, b-roll, progress bar, exports, QC |
| `reel-clipping-30s` | Strategy + scripts to clip 25-35 s self-contained reels from long footage at scale |
| `creative-video-editor` | Pre-render creative planning: edit blueprint from a transcript, b-roll vault, b-roll matching and gap report |
| `video-publisher` | Simple captions, audio-preservation proof, approval package, HighLevel scheduling with dry-run and hold-for-approval |
| `automated-video-editor` | Intake classification (single / multi-clip / batch), multi-clip merge to 9:16, queue and slot logic |
| `highlevel-social-planner` | Post/schedule to connected channels through the HighLevel Social Planner API |

How they fit together: strategy decides the **offer** (front-end-offer-strategist) and the **awareness stage**; `awareness-funnels-for-video` turns that into a video brief; hooks come from `hook-and-content-playbooks`; the editing skills build the video; message match is checked; the publisher schedules drafts for approval.

`pipeline/` scripts: see [Pipeline reference](#pipeline-reference).

## Import this repo into your Grok Bot account

Give your Video Editor bot the whole skill set in four steps:

1. **Give the bot the repo.** Send your bot the repo link and say:
   > Clone this repo onto your machine, keep it checked out, and install every folder in `skills/` as a skill for my Video Editor. Then run `python scripts/check_setup.py` and tell me what is missing.
2. **Check that all 20 skills were installed.** Ask: "List the skills you now have." You should see the 14 strategy skills and 6 editing and publishing skills named above (plus any skills you already had). If the bot says the repo is empty, the repo owner has not pushed the files yet, or the link is wrong or private: ask the owner to confirm the repo is public (or that you have access) and that the `main` branch contains the `skills/` folder.
3. **Fill your own facts.** Copy `examples/brand-config.example.json` to `brand-config.json` and tell the bot your brand, offers (one TOFU, one BOFU), avatar, tone, approved claims and CTA. Put keys (such as `GHL_KEY`) in environment variables, never in chat or in the repo.
4. **Run it.** Drop a raw video in your footage folder and ask: "Use awareness-funnels-for-video: make a Problem Aware TOFU Reel for [OFFER] in Style C, hold it for my approval." The bot will brief, edit, caption, export 9:16 and 4:5, and prepare a draft; nothing is published until you approve.

Manual install into other agents: `./scripts/install_skills.sh <target-skills-dir>` copies **every** folder in `skills/` (see below).

## Prerequisites

- Python 3.10+ and `pip`
- **FFmpeg** (with libass for subtitle burn-in) and `ffprobe` on your PATH
- A transcription engine: the scripts use **faster-whisper** (runs locally on CPU or GPU; first run downloads the model, "medium" recommended)
- Fonts (free): Inter Tight, Plus Jakarta Sans, Anton: see `fonts/README.md`
- MediaPipe selfie segmenter model (only for the speaker cut-out in `layout` events): see `models/README.md`
- Optional: a HighLevel / GoHighLevel (or white-label) account with a Private Integration key, only if you want to schedule posts

```bash
git clone <this repo> video-editor-skills && cd video-editor-skills
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/check_setup.py          # tells you what is still missing
```

## Install the skills in your agent

Each `skills/<slug>/` folder contains a `SKILL.md` (name + description front matter, then instructions) and optional `scripts/`, `references/`, `templates/`.

| Agent | How |
|---|---|
| **Grok Bot** | See [Import this repo into your Grok Bot account](#import-this-repo-into-your-grok-bot-account). In short: have the bot clone the repo, then install the folders in `skills/` as skills. Keep the repo checked out: the skills call `pipeline/` and `skills/<slug>/scripts/`. |
| **Claude Code** | `./scripts/install_skills.sh ~/.claude/skills` (user level) or `./scripts/install_skills.sh .claude/skills` (project level) |
| **Cursor** | `./scripts/install_skills.sh .cursor/skills` (check your Cursor version's docs for the current skills location), or paste a SKILL.md into a project rule |
| **Any other agent** | Copy the folders to wherever it loads skills from, or paste each `SKILL.md` into its system/project instructions. Run commands from the repo root. |

## Configure your brand (5 minutes)

```bash
cp examples/brand-config.example.json brand-config.json     # git-ignored
```

Edit `brand-config.json`:

| Key | What to set |
|---|---|
| `brand_name`, `mark_text` | your brand as it should appear on the brand mark and end card |
| `presenter_name`, `personal_brand_mark` | the on-camera person's name tag |
| `cta_text` | end-of-video call to action, e.g. "Message this page" (avoid URLs/keywords until the automation behind them is live) |
| `default_outro_sub` | sub-line on the end card (offer / event name) |
| `styles.A/B/C` | accent colour (`accent_hex`) and caption font family (`ass_font`) for each style |
| `fonts` | font files for the compositor |
| `name_fixes` | regex → replacement list for names/brands the transcriber mishears |
| `paths` | output, staging, b-roll, photo and model folders (relative paths resolve from the repo root) |
| `reels30` | clip length, keyword lists, content pillars, words that must never appear on screen |
| `social_planner` | `YOUR_LOCATION_ID`, `YOUR_GHL_SUBACCOUNT`, target channel names, approval hold, posting slots, timezone |
| `folders` | your cloud folders for raw footage, finished videos and 30-second reels |

Put secrets (`GHL_KEY`, etc.) in environment variables or a git-ignored `.env` (see `.env.example`), never in the config you commit.

## Run the editing pipeline

```bash
# 1. one command, automatic hook from the title
python pipeline/run_job.py --src raw/my_video.mov --workdir workspace/work/my_video --title "My Video Title" --style A

# 2. for a polished edit: stop after prep, inspect, add events, then render
python pipeline/run_job.py --src raw/my_video.mov --workdir workspace/work/my_video --title "My Video Title" --style B --steps transcribe,init,prep
python pipeline/show_words.py workspace/work/my_video          # word indexes
#   edit workspace/work/my_video/job.json   (see docs/JOB_FORMAT.md and examples/job.example.json)
python pipeline/run_job.py --src raw/my_video.mov --workdir workspace/work/my_video --style B --steps prep,render,finish
```

Output (in `paths.ready_dir` and staged to `paths.stage_dir`): `<slug> - 9x16 MASTER.mp4`, `<slug> - 4x5.mp4`, `.srt`, `notes.md` (cuts, on-screen text, sources, flags, QC) and QC stills. Rotate styles A → B → C across a batch.

QC checks: 1080x1920 / 1080x1350, audio vs video length, no black or frozen frames, no caption overlaps, audio correlation vs the source and RMS ratio.

## Run the 30-second reel clipping pipeline

```bash
python pipeline/reels30/transcribe_sources.py /path/to/footage      # incremental, skips finished files
python pipeline/reels30/build_sources.py
python pipeline/reels30/find_segments.py                            # -> candidates.json (scored windows)
python pipeline/reels30/build_clips.py --top 300                    # auto titles; or --hooks hooks.json for hand-written hooks
python pipeline/reels30/run_wave.py 1 40                            # render clips 1-40 (REEL_WORKERS=3 parallel)
python pipeline/reels30/qc.py
```

Review the shortlist by hand before rendering everything (see `skills/reel-clipping-30s/SKILL.md`). Upload the `rendered/` folder to the cloud folder in `folders.thirty_second_reels`.

## Schedule in HighLevel (optional)

```bash
export GHL_KEY=...  GHL_LOC_ID=YOUR_LOCATION_ID  GHL_USER_ID=YOUR_GHL_USER_ID
python skills/video-publisher/scripts/publish_highlevel_reel.py --video-url https://your-host/final.mp4 --caption "..." --target "YOUR_FACEBOOK_PAGE_NAME" --out dry_run.json   # dry-run by default
```

Add `--live` only after the account owner has approved. The kit's default is **drafts and approval first**; HighLevel needs a public media URL.

## Pipeline reference

| Script | Purpose |
|---|---|
| `pipeline/brandcfg.py` | loads `brand-config.json` for every script |
| `pipeline/transcribe.py` | audio extraction + word-level transcript |
| `pipeline/prep_cuts.py` | dead-air cuts, base_cut.mov, styled ASS captions, SRT |
| `pipeline/render_premium.py` | the Style A/B/C compositor |
| `pipeline/finish_premium.py` | audio mux, 9:16 + 4:5 export, QC, notes, staging |
| `pipeline/run_job.py` | orchestrates the five steps for one video |
| `pipeline/show_words.py` | prints word indexes for `job.json` |
| `pipeline/reels30/*.py` | transcribe_sources, build_sources, find_segments, build_clips, render30, run_wave, qc, fixes |

## Good practice

- Keep the speaker's words and meaning. Cut dead air and false starts, not content.
- Don't invent numbers. Use `flags` to list every claim, price or income figure for human review.
- Check licences for stock b-roll and fonts; label real event photos with the event and place.
- Never commit raw footage, transcripts, `brand-config.json`, `.env` or API keys (the `.gitignore` covers the common cases).
- Approve before you publish: use drafts/dry-runs until a human says go.

## Troubleshooting

| Problem | Fix |
|---|---|
| Garbled or different transcript on each run | use `--compute-type float32` (the default here); `int8` can be unstable on a busy CPU |
| Captions use the wrong font | install the fonts system-wide or put static TTFs in `fonts/`; match `styles.X.ass_font` to the family name |
| `ass` filter missing | install an FFmpeg build with libass |
| Layout cards fail | download the segmenter model (see `models/README.md`) |
| Portrait phone clip is sideways | the scripts read the rotation tag; re-export from the phone as H.264 if it persists |

## Licence

Add a LICENSE file of your choice before publishing (none is included yet).
