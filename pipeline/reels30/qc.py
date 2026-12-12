#!/usr/bin/env python3
import json,subprocess,os,sys,re,csv
import numpy as np
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from brandcfg import load_brand, ass_col, ff_col
BR = load_brand(); RC = BR['reels30']; R = BR['paths']['reels_dir']
S={s['id']:s for s in json.load(open(R+'/sources.json'))}
rows=[r for r in json.load(open(R+'/clips.json')) if r.get('status')!='dropped']
CACHE={}
res=json.load(open(R+'/qc.json')) if os.path.exists(R+'/qc.json') else {}
def pcm(path,ss=None,t=None,stream=None):
    cmd=['ffmpeg','-v','error']+(['-ss',f'{ss:.3f}'] if ss is not None else [])+(['-t',f'{t:.3f}'] if t else [])+['-i',path]+(['-map',f'0:{stream}'] if stream else ['-map','0:a:0'])+['-ac','1','-ar','8000','-f','s16le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,dtype=np.int16).astype(np.float32)
for r in rows:
    f=f"{R}/rendered/{r['file']}"
    if not os.path.exists(f) or (r['file'] in res and res[r['file']].get('v')==4): continue
    if not os.path.exists(f[:-4]+'.segs.json'): continue
    pr=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height:format=duration','-of','json',f],capture_output=True,text=True).stdout)
    v=[s for s in pr['streams'] if s['codec_type']=='video'][0]; dur=float(pr['format']['duration'])
    lg=subprocess.run(['ffmpeg','-v','info','-i',f,'-vf','blackdetect=d=0.5:pix_th=0.10,freezedetect=n=0.002:d=2.5','-an','-f','null','-'],capture_output=True,text=True).stderr
    black=len(re.findall('black_start',lg)); freeze=len(re.findall('freeze_start',lg))
    sg=json.load(open(f[:-4]+'.segs.json'))['segs']; s=S[r['source_id']]
    ai=[l.split(',')[0] for l in subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index,codec_name','-of','csv=p=0',s['path']],capture_output=True,text=True).stdout.split() if l.split(',')[1:] and l.split(',')[1] not in('','unknown')][0]
    full=CACHE.get(s['id'])
    if full is None: CACHE.clear(); full=CACHE[s['id']]=pcm(s['path'],None,None,ai)
    out=pcm(f); off=0; cors=[]
    for a,b in sg:
        y=out[int(off*8000):int((off+b-a)*8000)]; off+=b-a
        if len(y)<8000: continue
        lo=max(0,int((a-1)*8000)); win=full[lo:int((b+1)*8000)]
        nn=1<<int(np.ceil(np.log2(len(win)+len(y))))
        cc=np.fft.irfft(np.fft.rfft(win,nn)*np.conj(np.fft.rfft(y,nn)),nn)[:max(1,len(win)-len(y))]
        k=int(np.argmax(cc)); seg=win[k:k+len(y)]; m=min(len(seg),len(y))
        cors.append((float(np.corrcoef(seg[:m],y[:m])[0,1]),len(y),(lo+k)/8000-a))
    best=min(c[0] for c in cors) if cors else 0
    lagmax=max(abs(c[2]) for c in cors) if cors else 0
    ok= v['width']==1080 and v['height']==1920 and 25<=dur<=35.5 and best>0.85 and lagmax<0.08 and black==0 and freeze==0
    res[r['file']]={'n':r['n'],'w':v['width'],'h':v['height'],'dur':round(dur,2),'vcodec':v['codec_name'],'audio_corr':round(best,4),'max_lag_s':round(lagmax,3),'black':black,'freeze':freeze,'pass':ok,'v':4}
    print(r['n'],res[r['file']],flush=True)
json.dump(res,open(R+'/qc.json','w'),indent=1)
