#!/usr/bin/env python3
"""run_job.py - one-command orchestrator for a single video.

  python pipeline/run_job.py --src raw/my_video.mov --workdir workspace/work/my_video \
         --title "My Video Title" --style A [--steps transcribe,prep,render,finish]

Steps (each can be re-run on its own):
  transcribe : audio16k.wav + transcription_medium.json   (transcribe.py)
  init       : writes job.json from a minimal template if it does not exist yet
  prep       : dead-air cuts, base_cut.mov, captions_916.ass, captions.srt, cut.json   (prep_cuts.py)
  render     : comp.mp4, video only (render_premium.py)  - audio is muxed later from base_cut.mov
  finish     : 9:16 MASTER + 4:5 + .srt + notes.md + QC stills + audio verification, staged to stage_dir (finish_premium.py)

Edit job.json between 'prep' and 'render' to add callouts, cards, b-roll, photos, zooms and word fixes
(see docs/JOB_FORMAT.md). Run show_words.py <workdir> to see the word indexes.
"""
import argparse, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brandcfg import load_brand


def py(script, *args):
    cmd = [sys.executable, os.path.join(HERE, script), *args]
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def init_job(workdir, src, title, style, slug):
    jp = os.path.join(workdir, "job.json")
    if os.path.exists(jp):
        print("job.json exists - keeping it"); return
    tr = json.load(open(os.path.join(workdir, "transcription_medium.json")))
    words = [w for s in tr["segments"] for w in s["words"]]
    # hook: the title split into up to 3 short lines; ends ~3.5 s in
    t_words = title.upper().split()
    per = max(1, -(-len(t_words) // 3))
    lines = [" ".join(t_words[i:i + per]) for i in range(0, len(t_words), per)][:3]
    end_idx = next((i for i, w in enumerate(words) if w["end"] > 3.5), min(8, len(words) - 1))
    job = {
        "src": os.path.abspath(src), "title": title, "slug": slug, "style": style,
        "amap": "0:a:0", "face_y": 760, "pill_text": "WATCH THIS", "outro_sub": load_brand()["default_outro_sub"],
        "hook": {"lines": lines, "end": f"e:{end_idx}+0.2", "pill": f"s:{max(0, end_idx - 3)}"},
        "zooms": [], "fixes": {}, "flags": [],
        "events": [{"type": "outro", "s": max(0.0, round(words[-1]["end"] - 1.0, 2)) if words else 0.0}],
    }
    json.dump(job, open(jp, "w"), indent=1)
    print("wrote", jp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--workdir", required=True)
    ap.add_argument("--title", default="Untitled"); ap.add_argument("--style", default="A", choices=list("ABC"))
    ap.add_argument("--slug", default=None); ap.add_argument("--model", default="medium")
    ap.add_argument("--steps", default="transcribe,init,prep,render,finish")
    a = ap.parse_args()
    steps = a.steps.split(",")
    wd = os.path.abspath(a.workdir); os.makedirs(wd, exist_ok=True)
    slug = a.slug or re.sub(r"[^A-Za-z0-9 _-]", "", a.title).strip() + f" - Style {a.style}"
    if "transcribe" in steps: py("transcribe.py", a.src, wd, "--model", a.model)
    if "init" in steps: init_job(wd, a.src, a.title, a.style, slug)
    if "prep" in steps: py("prep_cuts.py", wd)
    if "render" in steps:
        py("render_premium.py", wd, os.path.join(wd, "comp_tmp.mp4"))
        os.replace(os.path.join(wd, "comp_tmp.mp4"), os.path.join(wd, "comp.mp4"))
    if "finish" in steps: py("finish_premium.py", wd)
    print("done:", wd)


if __name__ == "__main__":
    main()
