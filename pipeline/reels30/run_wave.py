#!/usr/bin/env python3
"""run_wave.py N1 N2 : render clips N1..N2 from clips.json into rendered/ (REEL_WORKERS parallel, default 3)"""
import json,sys,os,subprocess
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from brandcfg import load_brand, ass_col, ff_col
BR = load_brand(); RC = BR['reels30']; R = BR['paths']['reels_dir']
from concurrent.futures import ThreadPoolExecutor
S={s['id']:s for s in json.load(open(R+'/sources.json'))}
rows=[r for r in json.load(open(R+'/clips.json')) if r.get('status')!='dropped']
a,b=int(sys.argv[1]),int(sys.argv[2])
os.makedirs(R+'/rendered',exist_ok=True); os.makedirs(R+'/jobs',exist_ok=True)
def job(r):
    s=S[r['source_id']]
    out=f"{R}/rendered/{r['file']}"
    if os.path.exists(out) and os.path.getsize(out)>100000: return r['n'],'skip'
    cj={'path':s['path'],'words':s['words'],'in':r['in'],'out':r['out'],'src_dur':s['dur'],'w':s['w'],'h':s['h'],'style':r['style'],'hook':r['hook'],'brand':r['brand'],'label':r['label'],'repl':r['repl']}
    jp=f"{R}/jobs/{r['n']:03d}.json"; json.dump(cj,open(jp,'w'))
    p=subprocess.run(['python3',os.path.join(HERE,'render30.py'),jp,out],capture_output=True,text=True)
    return r['n'],(p.stdout+p.stderr).strip()[-300:]
with ThreadPoolExecutor(int(os.environ.get('REEL_WORKERS','3'))) as ex:
    for n,msg in ex.map(job,[r for r in rows if a<=r['n']<=b]): print(n,msg,flush=True)
