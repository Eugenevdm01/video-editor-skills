#!/usr/bin/env python3
"""build_clips.py [--top N] [--hooks hooks.json] : candidates.json -> clips.json

Without --hooks every candidate in the top N by score becomes a clip with an automatic title/hook
(first words of the clip). For the best quality, hand-write hooks.json:
  {"H": {"<candidate index>": ["Clip title", "Hook shown on screen (<= 7 words)", "P1", "personal"]},
   "REPL": {"<candidate index>": [["whispered word", "Correct Word"]]}}
(the 4th item is optional: "personal" uses personal_brand_mark instead of mark_text).
Clips whose text contains a word from reels30.banned_words (e.g. URLs / keywords you must not show) are marked 'dropped'.
Styles rotate A, B, C by clip number.
"""
import json, os, re, sys
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from brandcfg import load_brand, ass_col, ff_col
BR = load_brand(); RC = BR['reels30']; R = BR['paths']['reels_dir']

top = int(sys.argv[sys.argv.index('--top') + 1]) if '--top' in sys.argv else 300
hp = sys.argv[sys.argv.index('--hooks') + 1] if '--hooks' in sys.argv else os.path.join(R, 'hooks.json')
S = {s['id']: s for s in json.load(open(R + '/sources.json'))}
C = json.load(open(R + '/candidates.json'))
hk = json.load(open(hp)) if os.path.exists(hp) else None
PIL = RC['pillars']; PK = RC.get('pillar_keywords', {}); BAN = [b.lower() for b in RC.get('banned_words', [])]
LABELS = RC.get('source_labels', {})   # {"substring of source path": "label shown 0.1-3.2 s"}
rows = []
order = sorted(range(len(C)), key=lambda k: -C[k]['score'])[:top]
for k in (order if hk is None else [int(x) for x in hk['H']]):
    c = C[k]; s = S[c['src']]
    if hk:
        h = hk['H'][str(k)]; t, hook, pil = h[0], h[1], h[2]; personal = len(h) > 3 and h[3] == 'personal'
        repl = hk.get('REPL', {}).get(str(k), [])
    else:
        words = re.sub(r'[^\w\s\'-]', '', c['text']).split()
        t = ' '.join(words[:7]).title(); hook = ' '.join(words[:6]); repl = []; personal = False
        low = c['text'].lower()
        pil = next((p for p, kws in PK.items() if any(x in low for x in kws)), next(iter(PIL)))
    label = next((v for kk, v in LABELS.items() if kk in s['path']), '')
    status = 'dropped' if any(b in c['text'].lower() for b in BAN) else 'shortlisted'
    rows.append({'cand': k, 'source_id': c['src'], 'source_path': s['path'], 'in': c['in'], 'out': c['out'], 'title': t, 'hook': hook,
                 'pillar': pil, 'pillar_name': PIL.get(pil, pil), 'brand': 'personal' if personal else 'brand', 'label': label,
                 'tier': c['tier'], 'scores': {'hook': c['hook_s'], 'clarity': c['clarity_s'], 'value': c['value_s']},
                 'score': c['score'], 'repl': repl, 'text': c['text'], 'status': status})
rows.sort(key=lambda r: -r['score'])
n = 0
for r in rows:
    if r['status'] == 'dropped': continue
    n += 1; r['n'] = n; r['style'] = 'ABC'[(n - 1) % 3]
    safe = re.sub(r'[\\/:*?"<>|]', '', r['title']).strip()
    r['file'] = f"30s - {n:03d} - {safe}.mp4"
rows = [r for r in rows if r['status'] != 'dropped'] + [r for r in rows if r['status'] == 'dropped']
json.dump(rows, open(R + '/clips.json', 'w'), indent=1)
from collections import Counter
print(len(rows), 'clips;', 'dropped by banned words:', sum(r['status'] == 'dropped' for r in rows), Counter(r['pillar'] for r in rows))
