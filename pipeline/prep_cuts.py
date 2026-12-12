#!/usr/bin/env python3
"""prep_cuts.py <workdir> : cut.json (frame-snapped dead-air cuts), base_cut.mov (video + PCM audio, cuts only), captions_916.ass, captions.srt.
Reads job.json (src, fixes, layout window for caption lift)."""
import json, wave, numpy as np, subprocess, sys, re, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from brandcfg import load_brand, ass_col
BR=load_brand()
D=os.path.abspath(sys.argv[1]); os.chdir(D)
job=json.load(open('job.json')); SRC=job['src']
d=json.load(open('transcription_medium.json'))
ws=[dict(w) for s in d['segments'] for w in s['words']]
for w in ws: w['word']=w['word'].strip()
au=wave.open('audio16k.wav'); A=np.frombuffer(au.readframes(au.getnframes()),np.int16).astype(np.float32)/32768
DUR=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC]))
def quiet(lo,hi):
    best=None
    for t in np.arange(lo,max(lo+0.011,hi-0.01),0.005):
        x=A[int(t*16000):int(t*16000)+160]; e=float(np.sqrt(np.mean(x**2))) if len(x) else 0
        if best is None or e<best[0]: best=(e,t+0.005)
    return round(best[1],3)
drop_ranges=[(quiet(a-0.06,a+0.06),quiet(b-0.06,b+0.06)) for a,b in job.get('drop_src',[])]   # optional [[src_start,src_end]] to remove (e.g. false starts)
segs=[]; s0=max(0.0, ws[0]['start']-0.25) if ws[0]['start']>0.6 else 0.0
for i in range(len(ws)-1):
    a,b=ws[i]['end'],ws[i+1]['start']
    if b-a>0.28:
        c1=quiet(a+0.04,a+0.10); c2=quiet(b-0.10,b-0.04)
        if c2-c1>0.08: segs.append((s0,c1)); s0=c2
segs.append((s0,min(DUR,ws[-1]['end']+0.45)))
for x0,x1 in drop_ranges:
    out=[]
    for a,b in segs:
        if b<=x0 or a>=x1: out.append((a,b))
        else:
            if a<x0: out.append((a,x0))
            if b>x1: out.append((x1,b))
    segs=out
segs=[(round(x*30)/30,round(y*30)/30) for x,y in segs]
segs=[(x,y) for x,y in segs if y-x>0.05]
total=sum(y-x for x,y in segs)
def m(t):
    off=0
    for x,y in segs:
        if t<x: return off
        if t<=y: return off+(t-x)
        off+=y-x
    return off
def inside(t): return any(x<=t<=y for x,y in segs)
words=[dict(w,s=round(m(w['start']),3),e=round(m(w['end']),3),kept=inside((w['start']+w['end'])/2)) for w in ws]
json.dump({'segments':segs,'duration':total,'words':words,'src_duration':DUR},open('cut.json','w'),indent=0)
# base cut
fc='';lab='';AMAP=job.get('amap','0:a:0')
for i,(a,b) in enumerate(segs):
    fa,fb=round(a*30),round(b*30); fo=round((fb-fa)/30-0.015,4)
    fc+=f"[0:v:0]trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS[v{i}];[{AMAP}]atrim=start_sample={fa*1600}:end_sample={fb*1600},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.015,afade=t=out:st={fo}:d=0.015[a{i}];"
    lab+=f"[v{i}][a{i}]"
fc+=f"{lab}concat=n={len(segs)}:v=1:a=1[vc][ac];[vc]fps=30,format=yuv420p[vo]"
if not os.path.exists('base_cut.mov') or os.path.getmtime('base_cut.mov')<os.path.getmtime('job.json'):
    subprocess.run(['ffmpeg','-v','error','-y','-threads','3','-i',SRC,'-filter_complex',fc,'-map','[vo]','-map','[ac]','-c:v','libx264','-preset','fast','-crf','12','-c:a','pcm_s24le','-ar','48000','base_cut.mov'],check=True)
# captions
FIX={int(k):v for k,v in job.get('fixes',{}).items()}
cw=[]
for i,w in enumerate(words):
    if not w['kept']: continue
    wd=FIX.get(i,w['word'])
    if wd=='': continue
    if cw and (wd.startswith('-') or wd.startswith('%')): cw[-1]['word']+=wd; cw[-1]['end']=w['e']; continue
    cw.append({'word':wd,'start':w['s'],'end':w['e']})
def L(c): return len(' '.join(x['word'] for x in c))
def chunks_of(ws):
    phrases=[];cur=[]
    for w in ws:
        if cur and (w['start']-cur[-1]['end']>0.45 or (w['word'].lower() in ('and','so','but','then') and len(cur)>=3)):
            phrases.append(cur);cur=[]
        cur.append(w)
        if re.search(r'[.,?!]$',w['word']): phrases.append(cur);cur=[]
    if cur: phrases.append(cur)
    def split(p):
        if len(p)<=4 and L(p)<=20: return [p]
        n=max(2,-(-len(p)//4))
        while True:
            size=-(-len(p)//n); parts=[p[i:i+size] for i in range(0,len(p),size)]
            if all(L(x)<=20 for x in parts) or n>=len(p): return parts
            n+=1
    ch=[]
    for p in phrases: ch+=split(p)
    mm=[]
    for c_ in ch:
        if len(c_)==1 and mm and len(mm[-1])<=3 and L(mm[-1]+c_)<=20 and c_[0]['start']-mm[-1][-1]['end']<0.35 and not re.search(r'[.?!]$',mm[-1][-1]['word']):
            mm[-1]=mm[-1]+c_
        else: mm.append(c_)
    return mm
def tt(s):
    s=max(0,s);h=int(s//3600);mi=int(s%3600//60);sec=s%60
    return f"{h}:{mi:02d}:{sec:05.2f}"
def spec(x):
    if isinstance(x,(int,float)): return float(x)
    mm_=re.match(r'([se]):(\d+)([+-][\d.]+)?$',x); i=int(mm_.group(2)); off=float(mm_.group(3) or 0)
    return (words[i]['s'] if mm_.group(1)=='s' else words[i]['e'])+off
STY=job.get('style','A')
LAYS=[(spec(e['s']),spec(e['e'])+0.3) for e in job['events'] if e['type'] in ('layout','split')]
def esc(x): return x.replace('{','(').replace('}',')')
def up(x): return esc(x).upper()
# style C uses shorter kinetic chunks
if STY=='C':
    def chunks_c(ws):
        base=chunks_of(ws); out=[]
        for p in base:
            while len(p)>3 or (len(p)>1 and L(p)>16):
                k=2 if len(p)<=4 else 3
                k=min(k,len(p)-1)
                while k>1 and L(p[:k])>16: k-=1
                out.append(p[:k]); p=p[k:]
            out.append(p)
        return out
    ch=chunks_c(cw)
else:
    ch=chunks_of(cw)
HEADS={
'A':"""Style: Cap,@@F_A@@,100,&H00FFFFFF,&H000000FF,&H00000000,&H78000000,-1,0,0,0,100,100,1,0,1,7,4,5,110,150,0,1
Style: Name,@@F_A@@,52,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,1,0,1,4,2,7,90,90,0,1
Style: Sub,@@F_A@@,40,@@ACC_A@@,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,3,0,1,3,2,7,90,90,0,1""",
'B':"""Style: Cap,@@F_B@@,76,&H00161616,&H000000FF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,3,16,0,5,110,150,0,1
Style: Name,@@F_B@@,46,&H00161616,&H000000FF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,3,12,0,7,90,90,0,1
Style: Sub,@@F_B@@,36,&H00FFFFFF,&H000000FF,@@ACC_B@@,&H00000000,0,0,0,0,100,100,1,0,3,10,0,7,90,90,0,1""",
'C':"""Style: Cap,@@F_C@@,138,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,9,0,5,90,90,0,1
Style: Name,@@F_C@@,62,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,5,0,7,90,90,0,1
Style: Sub,@@F_C@@,44,&H00FFFFFF,&H000000FF,@@ACC_C@@,&H00000000,0,0,0,0,100,100,3,0,3,8,0,7,90,90,0,1"""}
_ST=BR['styles']
HEADS={k:v.replace('@@F_A@@',_ST['A']['ass_font']).replace('@@F_B@@',_ST['B']['ass_font']).replace('@@F_C@@',_ST['C']['ass_font'])
        .replace('@@ACC_A@@',ass_col(_ST['A']['accent_hex'])).replace('@@ACC_B@@',ass_col(_ST['B']['accent_hex'])).replace('@@ACC_C@@',ass_col(_ST['C']['accent_hex'])) for k,v in HEADS.items()}
ACC={k:'{\\c'+ass_col(_ST[k]['accent_hex'])+'&}' for k in 'ABC'}[STY]
BASE={'A':r'{\c&H00FFFFFF&}','B':r'{\c&H00161616&}','C':r'{\c&H00FFFFFF&}'}[STY]
head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
"""+HEADS[STY]+"""

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
CAPY=job.get('cap_y',{'A':1290,'B':1320,'C':1250}[STY])
ev=[];cx=540
for ci,c_ in enumerate(ch):
    nxt=ch[ci+1][0]['start'] if ci+1<len(ch) else min(total,c_[-1]['end']+0.6)
    cend=nxt if nxt-c_[-1]['end']<0.6 else c_[-1]['end']+0.35
    mid=(c_[0]['start']+c_[-1]['end'])/2
    inlay=any(a<=mid<=b for a,b in LAYS)
    cy=job.get('cap_y_layout',{'A':1450,'B':1440,'C':1450}[STY]) if inlay else CAPY
    for wi,w in enumerate(c_):
        s=c_[0]['start'] if wi==0 else w['start']
        e=c_[wi+1]['start'] if wi+1<len(c_) else cend
        if e<=s: continue
        if STY=='C':
            # kinetic: words appear one by one; newest word in accent with a pop
            parts=[]
            for j,x in enumerate(c_[:wi+1]):
                wd=up(x['word'])
                if j==wi: parts.append(ACC+r'{\fscx128\fscy128\t(0,90,\fscx100\fscy100)}'+wd+r'{\fscx100\fscy100}'+BASE)
                else: parts.append(wd)
            txt=' '.join(parts)
            ev.append(f"Dialogue: 0,{tt(s)},{tt(e)},Cap,,0,0,0,,{{\\an5\\pos({cx},{cy})}}{txt}")
        elif STY=='B':
            txt=' '.join((ACC+esc(x['word'])+BASE) if j==wi else esc(x['word']) for j,x in enumerate(c_))
            pop=r'{\fad(60,0)}' if wi==0 else ''
            ev.append(f"Dialogue: 0,{tt(s)},{tt(e)},Cap,,0,0,0,,{{\\an5\\pos({cx},{cy})}}{pop}{txt}")
        else:
            txt=' '.join((ACC+r'{\fscx106\fscy106}'+up(x['word'])+r'{\fscx100\fscy100}'+BASE) if j==wi else up(x['word']) for j,x in enumerate(c_))
            pop=r'{\fscx96\fscy96\t(0,90,\fscx100\fscy100)}' if wi==0 else ''
            ev.append(f"Dialogue: 0,{tt(s)},{tt(e)},Cap,,0,0,0,,{{\\an5\\pos({cx},{cy})}}{pop}{txt}")
PRES=BR['presenter_name']; MARK=BR['mark_text']
NM=job.get('name_y',{'A':1420,'B':1420,'C':1400}[STY])
if STY=='B':
    ev.append(f"Dialogue: 1,{tt(0.15)},{tt(3.2)},Name,,0,0,0,,{{\\pos(90,{NM})\\fad(200,250)}}{PRES}")
    ev.append(f"Dialogue: 1,{tt(0.15)},{tt(3.2)},Sub,,0,0,0,,{{\\pos(92,{NM+82})\\fad(200,250)}}{MARK.upper()}")
elif STY=='C':
    ev.append(f"Dialogue: 1,{tt(0.15)},{tt(3.0)},Name,,0,0,0,,{{\\pos(90,{NM})\\fad(120,200)}}{PRES.upper()}")
    ev.append(f"Dialogue: 1,{tt(0.15)},{tt(3.0)},Sub,,0,0,0,,{{\\pos(94,{NM+92})\\fad(120,200)}}{MARK.upper()}")
else:
    ev.append(f"Dialogue: 1,{tt(0.15)},{tt(3.3)},Name,,0,0,0,,{{\\pos(90,{NM})\\fad(250,250)}}{PRES.upper()}")
    ev.append(f"Dialogue: 1,{tt(0.15)},{tt(3.3)},Sub,,0,0,0,,{{\\pos(92,{NM+64})\\fad(250,250)}}{MARK.upper()}")
open('captions_916.ass','w').write(head+'\n'.join(ev)+'\n')
def st(s):
    ms=int(round(max(0,s)*1000));return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
o=[]
ch=chunks_of(cw)
for i,c_ in enumerate(ch,1):
    end=min(c_[-1]['end']+0.2, ch[i][0]['start'] if i<len(ch) else 1e9)
    o.append(f"{i}\n{st(c_[0]['start'])} --> {st(end)}\n{' '.join(x['word'] for x in c_)}\n")
open('captions.srt','w').write('\n'.join(o))
print('prep ok',D,len(segs),'segs',round(DUR,2),'->',round(total,2))
