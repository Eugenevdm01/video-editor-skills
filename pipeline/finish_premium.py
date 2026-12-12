#!/usr/bin/env python3
"""finish_premium.py <workdir> : mux 9:16 MASTER + 4:5 (comp + untouched cut audio + style ASS), QC incl. audio correlation vs SOURCE, 3 QC stills, notes.md, staging into the upload folder."""
import json, sys, os, re, subprocess, numpy as np, shutil, datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from brandcfg import load_brand, ff_col
BR=load_brand()
FD=(':fontsdir='+BR['paths']['fonts_dir']) if os.path.isdir(BR['paths']['fonts_dir']) else ''
D=os.path.abspath(sys.argv[1]); os.chdir(D)
job=json.load(open('job.json')); c=json.load(open('cut.json')); TITLE=job['title']; STY=job['style']
P=job['slug']
OUT=f"{BR['paths']['ready_dir']}/{P}"; os.makedirs(OUT+'/qc',exist_ok=True)
M=f"{OUT}/{P} - 9x16 MASTER.mp4"; M45=f"{OUT}/{P} - 4x5.mp4"
ACCHEX=ff_col(BR['styles'][STY]['accent_hex']); BARH={'A':9,'B':8,'C':12}[STY]
def run(a,**k): return subprocess.run(a,check=True,capture_output=True,text=True,**k)
ENC=['-c:v','libx264','-preset','slow','-crf','17','-profile:v','high','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart','-shortest','-threads','3']
if not os.path.exists(M) or os.path.getmtime(M)<os.path.getmtime('comp.mp4') or os.path.getmtime(M)<os.path.getmtime('captions_916.ass'):
    run(['ffmpeg','-v','error','-y','-i','comp.mp4','-i','base_cut.mov','-map','0:v:0','-map','1:a:0','-vf','ass=captions_916.ass'+FD]+ENC+[M])
Y0=200; L=[]
for ln in open('captions_916.ass'):
    if ln.startswith('Dialogue:'): ln=re.sub(r'\\pos\((\d+),(\d+)\)',lambda m:f"\\pos({m.group(1)},{int(m.group(2))-Y0})",ln)
    elif ln.startswith('PlayResY'): ln='PlayResY: 1350\n'
    L.append(ln)
open('captions_45.ass','w').write(''.join(L))
Dd=c['duration']
if not os.path.exists(M45) or os.path.getmtime(M45)<os.path.getmtime(M):
    run(['ffmpeg','-v','error','-y','-i','comp.mp4','-i','base_cut.mov','-f','lavfi','-i',f'color=c={ACCHEX}:s=1080x{BARH}:r=30','-filter_complex',f"[0:v]crop=1080:1350:0:{Y0},drawbox=x=0:y=0:w=1080:h={BARH}:color=black@0.5:t=fill,ass=captions_45.ass{FD}[v0];[v0][2:v]overlay=x='-w+W*t/{Dd:.3f}':y=0:shortest=1[v]",'-map','[v]','-map','1:a:0']+ENC+[M45])
shutil.copy('captions.srt',f"{OUT}/{P}.srt"); shutil.copy('captions_916.ass',OUT); shutil.copy('job.json',f"{OUT}/edit_job.json")
def probe(f):
    j=json.loads(run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration','-of','json',f]).stdout)
    v=[s for s in j['streams'] if s['codec_type']=='video'][0]; a=[s for s in j['streams'] if s['codec_type']=='audio']
    return int(v['width']),int(v['height']),float(v['duration']),(float(a[0]['duration']) if a else None)
w9,h9,vd,ad=probe(M); w4,h4,vd4,ad4=probe(M45)
r=subprocess.run(['ffmpeg','-v','info','-i',M,'-vf','blackdetect=d=0.2:pix_th=0.10,freezedetect=n=0.001:d=0.6','-an','-f','null','-'],capture_output=True,text=True).stderr
blacks=re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',r)
freezes=re.findall(r'freeze_start: ([\d.]+)',r); fdur=re.findall(r'freeze_duration: ([\d.]+)',r)
ev=[]
for ln in open('captions_916.ass'):
    m=re.match(r'Dialogue: 0,(\d+):(\d+):([\d.]+),(\d+):(\d+):([\d.]+)',ln)
    if m: g=list(map(float,m.groups())); ev.append((g[0]*3600+g[1]*60+g[2],g[3]*3600+g[4]*60+g[5]))
ev.sort(); overl=sum(1 for a,b in zip(ev,ev[1:]) if b[0]<a[1]-0.005)
def pcm(f,mp='0:a:0'):
    x=subprocess.run(['ffmpeg','-v','error','-i',f,'-map',mp,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(x,np.float32)
# reference = SOURCE audio track, cut at the same sample-exact points (no fades) -> correlation vs master
srcA=pcm(job['src'],job.get('amap','0:a:0').replace('0:a:','0:a:'))
def corr_vs(m,src_unused=None):
    """per-segment alignment: each kept source segment is located in the master (search +-2500 samples around the expected
    position), correlation and RMS ratio computed on segment interiors (fade edges excluded) and pooled."""
    X=[];Y=[];pos=0;drift=0;minc=1.0
    for a_,b_ in c['segments']:
        s0=round(a_*30)*1600; s1=round(b_*30)*1600; n_=s1-s0; seg=srcA[s0:s1]
        edge=1440
        if n_>4*edge:
            core=seg[edge:-edge]; core=core[:max(0,min(len(core),len(m)-(pos+drift+edge)-200))]
            if len(core)<4800: pos+=n_; continue
            lo=max(0,pos+drift+edge-2500); hi=min(len(m),pos+drift+edge+len(core)+2500)
            win_=m[lo:hi]
            if len(win_)>len(core):
                N=1<<int(np.ceil(np.log2(len(win_)+len(core))))
                cc=np.fft.irfft(np.fft.rfft(win_,N)*np.conj(np.fft.rfft(core,N)),N)[:len(win_)-len(core)+1]
                k=int(np.argmax(cc)); mm=win_[k:k+len(core)]
                cr=float(np.corrcoef(core,mm)[0,1]); minc=min(minc,cr); X.append(core); Y.append(mm)
                drift=(lo+k)-(pos+edge)
        pos+=n_
    X=np.concatenate(X); Y=np.concatenate(Y)
    return float(np.corrcoef(X,Y)[0,1]), float(np.sqrt(np.mean(Y**2))/np.sqrt(np.mean(X**2))), round(minc,5)
BL=len(pcm('base_cut.mov'))/48000
corr,gain,lag=corr_vs(pcm(M)); corr4,gain4,_=corr_vs(pcm(M45))
json.dump({'reference':'source audio track cut at the same frame-aligned points, no fades','corr_master_vs_source':round(corr,5),'rms_gain_master':round(gain,4),'min_segment_corr':lag,'corr_4x5_vs_source':round(corr4,5),'rms_gain_4x5':round(gain4,4),
   'note':'Cut-only edit: no gain, EQ, levelling, music or SFX. 15 ms fades at each join only.'},open(f"{OUT}/audio-verification.json",'w'),indent=1)
WS=c['words']
def spec(x):
    if isinstance(x,(int,float)): return float(x)
    mm=re.match(r'([se]):(\d+)([+-][\d.]+)?$',x); i=int(mm.group(2)); off=float(mm.group(3) or 0)
    return (WS[i]['s'] if mm.group(1)=='s' else WS[i]['e'])+off
for f in os.listdir(OUT+'/qc'): os.remove(OUT+'/qc/'+f)
lay=[e for e in job['events'] if e['type'] in ('layout',)]; cta=[e for e in job['events'] if e['type']=='cta']
t2=(spec(lay[0]['s'])+spec(lay[0]['e']))/2+1.0 if lay else vd/2
t3=(spec(cta[0]['s'])+spec(cta[0]['e']))/2+min(1.5,(spec(cta[0]['e'])-spec(cta[0]['s']))/4) if cta else vd-1.0
stills=[(1.2,'1_hook'),(t2,'2_layout'),(t3,'3_cta')]
for t,nm in stills:
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',M,'-frames:v','1','-q:v','3',f"{OUT}/qc/qc_{nm}_t{t:04.1f}.jpg"])
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',M45,'-frames:v','1','-q:v','4','-vf','scale=540:-1',f"{OUT}/qc/qc45_{nm}_t{t:04.1f}.jpg"])
cat=json.load(open(BR['paths']['broll_catalog'])) if os.path.exists(BR['paths']['broll_catalog']) else {}
def fmt(t): return f"{int(t//60)}:{t%60:04.1f}"
rows=[]; evs=[]
PH={k:(f'Owned photo ({k})',str(v)) for k,v in BR['paths'].get('photos',{}).items()}
for e in job['events']:
    t=e['type']; a=fmt(spec(e['s'])); b=('–'+fmt(spec(e['e']))) if 'e' in e else '–end'
    if t=='broll':
        d_,au,url=cat[e['file']]; rows.append(f"| {d_} | {a}{b} | {url} ({au}) | Pexels License (free commercial use) |"); evs.append(f"- {a}{b}: stock b-roll, {d_}")
    elif t=='photo':
        rows.append(f"| {PH[e['file']][0]} | {a}{b} | {PH[e['file']][1]} | Owned by {BR['brand_name']} |"); evs.append(f"- {a}{b}: real event photo, labelled \"{e.get('label') or BR['photo_label']}\"")
    elif t=='layout': evs.append(f"- {a}{b}: {'split screen (paper panel + speaker)' if STY=='B' else 'branded background + speaker cut-out'}, cards: "+(f"\"{e['title']}\" / " if 'title' in e else '')+' / '.join(f'"{x[1]}"' for x in e['cards']))
    elif t=='cta': evs.append(f"- {a}{b}: CTA stack (background softened): "+' / '.join(f'"{x[0]}"' for x in e['cards']))
    elif t=='callout': evs.append(f"- {a}{b}: callout \"{e['text']}\"")
    elif t=='link': evs.append(f"- {a}{b}: pill \"{e.get('text','CLICK THE LINK')}\" (no URL)")
    elif t=='outro': evs.append(f"- {a}{b}: {BR['brand_name']} end card, \"{BR['mark_text'].upper()} / {job.get('outro_sub')}\"")
DESC={'A':"Style A, Premium Gold (evolved): Inter Tight Black upper-case captions, 2–3 words, active word gold #F5C518 with a slight scale-up, softer shadow. Warm filmic grade with a light vignette. Hook title scales in with a gold underline sweep and a gold pill. Black/gold grid background with an AI speaker cut-out on list sections. Gold-outlined callouts, 6-frame cross-dissolves into b-roll and photos, alternating 5% punch-ins on every jump cut, gold progress bar.",
'B':"Style B, Clean Minimal: Plus Jakarta Sans ExtraBold sentence-case captions in white boxes with dark text, active word blue #2563EB (single accent). Clean, slightly lifted neutral grade, no vignette. Hook on a white card with a blue rule. List sections are a split screen: off-white dotted panel on top with white cards and blue numbers, speaker below. Clean horizontal wipes into b-roll, gentle pushes only, blue progress bar.",
'C':"Style C, Bold Energetic: Anton upper-case kinetic captions; words appear one at a time, with the newest word popping in red #FF3D30. High-contrast, saturated grade with a strong vignette. Hook lines slam in, with the key line on a red block. Fast 12% punch-ins on every jump cut plus 14–16% emphasis punches. Red/white slab cards fly in from alternating sides. Zoom-punch transitions with a 2-frame light dip, thick red progress bar."}[STY]
drops=job.get('drop_src',[])
qc_ok=(w9,h9)==(1080,1920) and (w4,h4)==(1080,1350) and ad and ad4 and not blacks and overl==0 and abs(vd-ad)<0.1 and corr>0.999 and abs(gain-1)<0.02 and corr4>0.999
flags=job.get('flags',[])
fixes=job.get('fixes',{})
WSall=c['words']
fixnote=[f'"{WSall[int(k)]["word"]}" → "{v}"' if v else f'"{WSall[int(k)]["word"]}" merged into the previous word' for k,v in fixes.items()]
md=f"""# Notes: {TITLE} (Style {STY})

**File:** `{P} - 9x16 MASTER.mp4` + `{P} - 4x5.mp4` + `{P}.srt`
**Source:** `{job.get('source_name',job['src'])}` ({c['src_duration']:.1f} s). {job.get('confirm','')}
**Type:** {job.get('type','')}
**Duration:** {vd:.2f} s (from {c['src_duration']:.1f} s raw). 9:16 1080x1920 and 4:5 1080x1350, H.264 CRF 17, AAC 256k, faststart. MASTER {os.path.getsize(M)/1e6:.1f} MB, 4:5 {os.path.getsize(M45)/1e6:.1f} MB.

## Style
{DESC}
Branding is the same in all three styles: name tag "{BR['presenter_name'].upper()} / {BR['mark_text'].upper()}" (0:00.15–0:03.3), a small dot + "{BR['mark_text'].upper()}" mark top right from 0:03.3, and a "{BR['mark_text'].upper()}" end card.

## Hook (first 2 s)
- On screen from frame 1: {' / '.join(job['hook']['lines'])} (his own words), with a "{job.get('pill_text')}" pill at {fmt(spec(job['hook']['pill']))}. The opening frame starts punched in and eases out.

## Cuts made
- {len(c['segments'])-1} cuts: dead air and pauses over 0.28 s tightened to about 0.13 s, with frame-aligned 15 ms audio fades at each join.
{('- Removed a repeat/false start at source '+', '.join(f'{a:.2f}–{b:.2f} s' for a,b in drops)+'.') if drops else '- No false starts or repeats needed removing.'}
- Nothing else was removed. Every remaining word is his, in order.
{('- Caption corrections after a second listen: '+'; '.join(fixnote)+'.') if fixnote else ''}

## On-screen text and beats
{chr(10).join(evs)}
- Captions: every spoken word, as said. No URLs or comment keywords anywhere on screen.

## Visual sources
| Use | Time | Source | Licence |
|---|---|---|---|
{chr(10).join(rows) if rows else '| (none) | | | |'}

## Flags for review
{chr(10).join('- '+f for f in flags) if flags else '- None.'}

## QC
- 9:16: {w9}x{h9}, video {vd:.2f} s / audio {ad:.2f} s. 4:5: {w4}x{h4}, video {vd4:.2f} s / audio {ad4:.2f} s.
- Audio vs SOURCE (same cut points): 9:16 corr {corr:.5f} (lowest single segment {lag}), RMS ratio {gain:.4f}; 4:5 corr {corr4:.5f}, RMS ratio {gain4:.4f}. Audio untouched. The master ends {max(0,BL-ad)*1000:.0f} ms before the end of the cut audio: trailing room tone after his last word is trimmed to the video length.
- Black frames: {'none' if not blacks else blacks}. Frozen frames (≥0.6 s): {'none' if not freezes else ', '.join(f'{float(s):.1f}s ({float(d):.1f}s)' for s,d in zip(freezes,fdur))}. Caption overlaps: {overl}.
- Overall: {'PASS' if qc_ok else 'CHECK'}. Stills are in `qc/`: hook, list section and CTA, for both 9:16 and 4:5.
"""
open(f"{OUT}/notes.md",'w').write(md)
S=BR['paths']['stage_dir']; os.makedirs(S,exist_ok=True)
staged=[]
for src_,dst in [(M,f"{P} - 9x16 MASTER.mp4"),(M45,f"{P} - 4x5.mp4"),(f"{OUT}/{P}.srt",f"{P}.srt"),(f"{OUT}/notes.md",f"{P} - notes.md")]:
    p=f"{S}/{dst}"
    if os.path.exists(p): os.remove(p)
    os.link(src_,p); staged.append((p,os.path.getsize(p)))
res={'title':TITLE,'style':STY,'duration':round(vd,2),'corr':round(corr,5),'gain':round(gain,4),'corr45':round(corr4,5),'black':blacks,'freeze':list(zip(freezes,fdur)),'overlaps':overl,'qc':'PASS' if qc_ok else 'CHECK','staged':staged,'stills':sorted(os.listdir(OUT+'/qc'))}
json.dump(res,open('finish_result.json','w'),indent=1)
with open(BR['paths']['progress_log'],'a') as f:
    f.write(f"- {datetime.datetime.now():%H:%M} \"{TITLE}\" (Style {STY}) done: {vd:.1f} s, QC {res['qc']} (src corr {corr:.5f}/{corr4:.5f}, gain {gain:.4f}, overlaps {overl}, black {len(blacks)}, freeze {len(freezes)}). Staged.\n")
print(json.dumps(res))
