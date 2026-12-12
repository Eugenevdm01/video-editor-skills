#!/usr/bin/env python3
import json,re,sys
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from brandcfg import load_brand, ass_col, ff_col
BR = load_brand(); RC = BR['reels30']; R = BR['paths']['reels_dir']
S=json.load(open(R+'/sources.json'))
CONN={'and','which','because','or','then','but','that','also','so,','um','uh','um,','uh,','like','yeah','yeah,','okay','okay,'}
HOOKW=RC['hook_words']
VAL=RC['value_words']
SKIP=RC['skip_opener_regex']
MINS,MAXS,TARGET,GAP=RC['min_seconds'],RC['max_seconds'],RC['target_seconds'],RC['dead_air_gap']
FILL=['um','uh','you know','kind of','sort of','like,']
def eff(ws,i,j):
    d=ws[j]['e']-ws[i]['s']
    for k in range(i+1,j+1):
        g=ws[k]['s']-ws[k-1]['e']
        if g>GAP: d-= g-0.24
    return d
allc=[]
for src in S:
    ws=[w for w in src['words'] if w['w'].strip()]
    if len(ws)<40: continue
    starts=[0]+[k for k in range(1,len(ws)) if re.search(r'[.?!]$',ws[k-1]['w'].strip()) or ws[k]['s']-ws[k-1]['e']>0.9]
    ends=set(k for k in range(len(ws)) if re.search(r'[.?!]$',ws[k]['w'].strip()) or k==len(ws)-1 or ws[k+1]['s']-ws[k]['e']>0.9)
    for i in starts:
        first=ws[i]['w'].strip().lower().strip(',.')
        if first in CONN or ws[i]['w'].strip().lower() in CONN: continue
        head=' '.join(w['w'] for w in ws[i:i+6]).lower()
        if re.search(SKIP,head): continue
        best=None
        for j in sorted(ends):
            if j<=i: continue
            d=eff(ws,i,j)
            if d<MINS: continue
            if d>MAXS: break
            sc=-abs(d-TARGET)
            if best is None or sc>best[0]: best=(sc,j,d)
        if not best: continue
        j,d=best[1],best[2]
        text=' '.join(w['w'].strip() for w in ws[i:j+1]); tl=text.lower()
        hk=' '.join(w['w'] for w in ws[i:j+1] if w['s']<ws[i]['s']+3.2).lower()
        h=3+sum(1.2 for k in HOOKW if k in hk)+(1.5 if '?' in hk else 0)+(1 if re.search(r'\d',hk) else 0)+(1 if 'you' in hk else 0)
        wps=(j-i+1)/d
        cl=10-sum(tl.count(f)*0.6 for f in FILL)-(2 if wps<1.6 else 0)-(1 if tl.count(' i ')>8 else 0)
        v=min(10,2+sum(0.6*tl.count(k) for k in VAL)+(1.5 if re.search(r'\d',tl) else 0))
        tot=round(0.4*min(10,h)+0.3*max(0,cl)+0.3*v,2)
        allc.append({'src':src['id'],'in':round(ws[i]['s'],2),'out':round(ws[j]['e'],2),'eff':round(d,1),'i':i,'j':j,'text':text,'hook_s':round(min(10,h),1),'clarity_s':round(max(0,cl),1),'value_s':round(v,1),'score':tot})
# greedy de-overlap per source: keep if overlap with kept <= 45%
allc.sort(key=lambda c:-c['score'])
kept={}
out=[]
for c in allc:
    ks=kept.setdefault(c['src'],[])
    ov=max([max(0,min(c['out'],k['out'])-max(c['in'],k['in']))/(c['out']-c['in']) for k in ks]+[0])
    near=min([abs(c['in']-k['in']) for k in ks]+[99])
    if ov<=0.45: c['tier']=1
    elif ov<=0.72 and near>=8 and c['score']>=5.5: c['tier']=2
    else: continue
    ks.append(c); out.append(c)
json.dump(out,open(R+'/candidates.json','w'),indent=0)
print('raw windows',len(allc),'kept',len(out),'tier1',sum(c['tier']==1 for c in out))
from collections import Counter
print(Counter(c['src'] for c in out).most_common())
