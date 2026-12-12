#!/usr/bin/env python3
"""check_setup.py - verifies tools, Python packages, fonts, model and config placeholders."""
import importlib, os, shutil, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pipeline"))
from brandcfg import load_brand

ok = True
def line(flag, msg):
    global ok
    print(("[ok]   " if flag else "[FAIL] ") + msg); ok = ok and flag

for tool in ("ffmpeg", "ffprobe"):
    line(shutil.which(tool) is not None, f"{tool} on PATH")
for mod in ("numpy", "cv2", "PIL", "mediapipe", "faster_whisper", "requests"):
    try: importlib.import_module(mod); line(True, f"python module {mod}")
    except Exception as e: line(False, f"python module {mod} ({e})")
b = load_brand()
print("config:", b["_config_path"])
for k, f in b["fonts"].items(): line(os.path.exists(f["file"]), f"font {k}: {f['file']}")
line(os.path.exists(b["paths"]["segmenter_model"]), f"segmenter model (only needed for 'layout' events): {b['paths']['segmenter_model']}")
placeholders = [k for k in ("brand_name", "presenter_name", "mark_text") if str(b.get(k, "")).startswith("YOUR")]
if placeholders: print("[todo] replace placeholder values in brand-config.json:", ", ".join(placeholders))
sys.exit(0 if ok else 1)
