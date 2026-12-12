#!/usr/bin/env python3
"""build_sources.py : tx/*.json  ->  sources.json (id, path, duration, display size incl. rotation, words)."""
import glob, json, os, subprocess
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from brandcfg import load_brand, ass_col, ff_col
BR = load_brand(); RC = BR['reels30']; R = BR['paths']['reels_dir']

out = []
for p in sorted(glob.glob(os.path.join(R, 'tx', '*.json'))):
    j = json.load(open(p)); src = j['path']
    if not os.path.exists(src): print('missing source', src); continue
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=width,height:stream_side_data=rotation:format=duration', '-of', 'json', src], capture_output=True, text=True).stdout)
    st = pr['streams'][0]; rot = 0
    for sd in st.get('side_data_list', []) or []:
        if 'rotation' in sd: rot = int(sd['rotation'])
    w, h = st['width'], st['height']
    if abs(rot) % 180 == 90: w, h = h, w
    out.append({'id': j['key'], 'path': src, 'dur': float(pr['format']['duration']), 'w': w, 'h': h,
                'title': j['key'], 'words': j['words']})
json.dump(out, open(os.path.join(R, 'sources.json'), 'w'))
for o in out: print(o['id'], round(o['dur']), f"{o['w']}x{o['h']}", len(o['words']), 'words')
