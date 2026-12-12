"""Shared brand-config loader for every pipeline script.

Config lookup order:
  1. explicit path argument
  2. $VIDEO_BRAND_CONFIG
  3. ./brand-config.json            (current directory)
  4. <repo>/brand-config.json       (your private copy, git-ignored)
  5. <repo>/examples/brand-config.example.json  (placeholders - only good for a dry run)

Relative paths inside the config are resolved against the repo root so scripts work
no matter which folder they are run from.
"""
import json
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

DEFAULTS = {
    "brand_name": "YOUR_BRAND",
    "presenter_name": "YOUR NAME",
    "mark_text": "YOUR_BRAND",
    "personal_brand_mark": "YOUR NAME",
    "cta_text": "Message this page",
    "default_outro_sub": "YOUR OFFER NAME",
    "photo_label": "",
    "timezone": "UTC",
    "styles": {
        "A": {"name": "Premium Gold", "accent_hex": "#F5C518", "ass_font": "Inter Tight Black"},
        "B": {"name": "Clean Minimal", "accent_hex": "#2563EB", "ass_font": "Plus Jakarta Sans ExtraBold"},
        "C": {"name": "Bold Energetic", "accent_hex": "#FF3D30", "ass_font": "Anton"},
    },
    "fonts": {
        "A": {"file": "fonts/InterTight-VariableFont_wght.ttf", "variable": True},
        "B": {"file": "fonts/PlusJakartaSans-VariableFont_wght.ttf", "variable": True},
        "C": {"file": "fonts/Anton-Regular.ttf", "variable": False},
    },
    "paths": {
        "ready_dir": "workspace/ready",
        "stage_dir": "workspace/upload",
        "progress_log": "workspace/progress.md",
        "fonts_dir": "fonts",
        "segmenter_model": "models/selfie_multiclass.tflite",
        "broll_stock_dir": "workspace/broll/stock",
        "broll_catalog": "workspace/broll/stock/catalog.json",
        "photos": {},
        "reels_dir": "workspace/reels30",
    },
    "name_fixes": [],
    "reels30": {
        "target_seconds": 30,
        "min_seconds": 25,
        "max_seconds": 35,
        "dead_air_gap": 0.55,
        "hook_words": ["why", "how", "what", "secret", "mistake", "never", "stop", "nobody", "most", "biggest",
                       "best", "worst", "truth", "if you", "you need", "here's", "the problem", "don't", "real",
                       "actually", "million", "money", "free", "first", "only", "number"],
        "value_words": ["lead", "funnel", "system", "automat", "client", "sales", "sell", "money", "business", "ads",
                        "content", "ai", "crm", "book", "appointment", "offer", "market", "scale", "team", "follow",
                        "price", "value", "agency", "event", "customer", "dm", "email", "convert"],
        "skip_opener_regex": "^(hi|hey|hello)\\b",
        "pillars": {"P1": "Pillar one", "P2": "Pillar two", "P3": "Pillar three"},
        "banned_words": [],
    },
}


def _merge(base, over):
    out = dict(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict) and k not in ("photos",):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def _abs(p):
    p = Path(os.path.expanduser(str(p)))
    return str(p if p.is_absolute() else (REPO / p))


def load_brand(path=None):
    cands = [path, os.environ.get("VIDEO_BRAND_CONFIG"), "brand-config.json",
             REPO / "brand-config.json", REPO / "examples" / "brand-config.example.json"]
    cfg_path = next((Path(c) for c in cands if c and Path(c).exists()), None)
    raw = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path else {}
    cfg = _merge(DEFAULTS, raw)
    paths = cfg["paths"]
    for k, v in list(paths.items()):
        if k == "photos":
            paths[k] = {n: _abs(f) for n, f in v.items()}
        else:
            paths[k] = _abs(v)
    for f in cfg["fonts"].values():
        f["file"] = _abs(f["file"])
    cfg["_config_path"] = str(cfg_path) if cfg_path else "(defaults)"
    return cfg


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ass_col(h):
    """'#F5C518' -> '&H0018C5F5' (ASS uses BGR)."""
    r, g, b = hex_rgb(h)
    return "&H00%02X%02X%02X" % (b, g, r)


def ff_col(h):
    """'#F5C518' -> '0xF5C518' for ffmpeg colour filters."""
    return "0x" + h.lstrip("#").upper()
