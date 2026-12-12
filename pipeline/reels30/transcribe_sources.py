#!/usr/bin/env python3
"""transcribe_sources.py <folder-of-videos | list.json> [--model medium]

Word-level transcripts (faster-whisper, English forced by default) for every source video.
Output: <reels_dir>/tx/<key>.json  ({key, path, segments, words:[{w,s,e,p}]}).  Already-done files are skipped,
so you can re-run it whenever new footage arrives (incremental index).
list.json format: [{"key": "short_id", "path": "/abs/path/video.mov"}, ...]
"""
import glob, json, os, subprocess, sys, time
import numpy as np
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from brandcfg import load_brand, ass_col, ff_col
BR = load_brand(); RC = BR['reels30']; R = BR['paths']['reels_dir']

from faster_whisper import WhisperModel

arg = sys.argv[1]
model_name = sys.argv[sys.argv.index('--model') + 1] if '--model' in sys.argv else 'medium'
ctype = sys.argv[sys.argv.index('--compute-type') + 1] if '--compute-type' in sys.argv else 'float32'  # int8 is faster but was unstable on a busy CPU
lang = sys.argv[sys.argv.index('--language') + 1] if '--language' in sys.argv else 'en'
if os.path.isdir(arg):
    files = [{'key': os.path.splitext(os.path.basename(p))[0], 'path': os.path.abspath(p)}
             for ext in ('mov', 'mp4', 'm4v', 'MOV', 'MP4') for p in sorted(glob.glob(os.path.join(arg, f'**/*.{ext}'), recursive=True))]
else:
    files = json.load(open(arg))
OUT = os.path.join(R, 'tx'); os.makedirs(OUT, exist_ok=True)
m = WhisperModel(model_name, device='cpu', compute_type=ctype, cpu_threads=int(os.environ.get('WHISPER_THREADS','4')))
for f in files:
    key = f['key']; op = f'{OUT}/{key}.json'
    if os.path.exists(op): continue
    t = time.time()
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f['path'], '-map', '0:a:0', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    if len(a) < 16000:
        json.dump({'key': key, 'path': f['path'], 'words': [], 'segments': []}, open(op, 'w')); continue
    segs, inf = m.transcribe(a, language=lang, word_timestamps=True, vad_filter=True, beam_size=5, condition_on_previous_text=False)
    S = []; W = []
    for s in segs:
        S.append({'start': s.start, 'end': s.end, 'text': s.text.strip()})
        for w in (s.words or []): W.append({'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2), 'p': round(w.probability, 2)})
    json.dump({'key': key, 'path': f['path'], 'segments': S, 'words': W}, open(op, 'w'))
    print(key, round(len(a) / 16000), 's audio,', round(time.time() - t, 1), 's to transcribe', flush=True)
