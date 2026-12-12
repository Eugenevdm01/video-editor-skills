#!/usr/bin/env python3
"""render_premium.py <workdir> <out.mp4> : short-form video compositor with 3 styles (job['style'] A/B/C).
A Premium Gold (evolved gold/black/white), B Clean Minimal (off-white split layouts, blue accent), C Bold Energetic (high contrast, red accent, fast punch-ins).
Video only; audio is muxed later from base_cut.mov untouched."""
import json, subprocess, sys, math, re, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
cv2.setNumThreads(2)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandcfg import load_brand, hex_rgb
BR = load_brand()
W,H,FPS=1080,1920,30
D=sys.argv[1]; OUT=os.path.abspath(sys.argv[2]); os.chdir(D)
job=json.load(open('job.json')); c=json.load(open('cut.json')); DUR=c['duration']; WS=c['words']; STY=job.get('style','A')
def spec(x):
    if isinstance(x,(int,float)): return float(x)
    mm=re.match(r'([se]):(\d+)([+-][\d.]+)?$',x); i=int(mm.group(2)); off=float(mm.group(3) or 0)
    return (WS[i]['s'] if mm.group(1)=='s' else WS[i]['e'])+off
GOLD=hex_rgb(BR['styles']['A']['accent_hex']); BLACK=(0,0,0); WHITE=(255,255,255); INK=(22,22,22); PAPER=(246,244,239)
ACC=hex_rgb(BR['styles'][STY]['accent_hex'])
_fc={}
def F(size,wt='Black'):
    size=int(size)
    # style A: font A; style B: font B (ExtraBold for Black/ExtraBold, else Bold); style C: font C (font A when wt=='Inter')
    key = 'B' if STY=='B' else ('C' if (STY=='C' and wt!='Inter') else 'A')
    spec_=BR['fonts'][key]; path=spec_['file']
    if not spec_.get('variable'): var=None
    elif key=='B': var='ExtraBold' if wt in ('Black','ExtraBold') else 'Bold'
    else: var='Black' if wt=='Inter' else wt
    k=(path,size,var)
    if k not in _fc:
        f=ImageFont.truetype(path,size)
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _fc[k]=f
    return _fc[k]
def fit(d,s,size,maxw,wt='Black'):
    while size>24 and d.textlength(s,font=F(size,wt))>maxw: size-=2
    return F(size,wt)
def clamp(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=clamp(x); return 1-(1-x)**3
def eio(x): x=clamp(x); return 3*x*x-2*x*x*x
def eback(x):
    x=clamp(x); c1=1.70158; c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
def prog(t,a,d): return clamp((t-a)/d)
def rr(d,box,r,fill=None,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def text_c(d,xy,s,font,fill,anchor='mm',stroke=0,sf=BLACK): d.text(xy,s,font=font,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=sf)
def outfade(t,a1,d=0.25): return 1-eo((t-a1)/d) if t>a1 else 1
def CAP(s): return s if STY=='B' else s.upper()

# ---- grade ----
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
_v=np.sqrt(((xx-540)/760)**2+((yy-900)/1250)**2)
VIG={'A':1-0.22*np.clip(_v-0.55,0,1)**1.5,'B':np.ones((H,W),np.float32),'C':1-0.38*np.clip(_v-0.45,0,1)**1.3}[STY][...,None].astype(np.float32)
def curve(k,lift=0,gain=1.0):
    x=np.arange(256)/255.0; s=x+k*(x-0.5)*(1-abs(2*x-1))*1.0  # mild S
    return np.clip((lift/255+s*gain)*255,0,255).astype(np.uint8)
if STY=='A': LUT=np.dstack([curve(0.10,0,1.02),curve(0.10,0,1.0),curve(0.10,-2,0.95)]); SAT=1.02
elif STY=='B': LUT=np.dstack([curve(0.02,10,0.965),curve(0.02,10,0.97),curve(0.02,12,0.975)]); SAT=0.90
else: LUT=np.dstack([curve(0.28,-6,1.03),curve(0.28,-6,1.0),curve(0.28,-6,0.99)]); SAT=1.14
LUT=LUT.reshape(256,1,3)
def grade(fr):
    g=cv2.LUT(np.ascontiguousarray(fr),LUT).astype(np.float32)
    if SAT!=1.0:
        lum=(g[...,0:1]*0.299+g[...,1:2]*0.587+g[...,2:3]*0.114); g=lum+SAT*(g-lum)
    if STY!='B': g=g*VIG
    return np.clip(g,0,255).astype(np.uint8)

# ---- events ----
EV=[]
for e in job['events']:
    e=dict(e); e['S']=spec(e['s']); e['E']=spec(e['e']) if 'e' in e else DUR+1; EV.append(e)
HOOK=job['hook']; HOOK_END=spec(HOOK['end']); PILL=spec(HOOK['pill'])
# cut points in output time (jump cuts) -> alternate framing to hide jumps
CUTS=[]; acc=0
for a,b in c['segments'][:-1]: acc+=b-a; CUTS.append(acc)
JUMP={'A':1.055,'B':1.0,'C':1.12}[STY]
RAMP={'A':0.28,'B':0.45,'C':0.07}[STY]
ZOOMS=[(spec(a),spec(b),z) for a,b,z in job.get('zooms',[])]
def seg_index(t):
    k=0
    for x in CUTS:
        if t>=x: k+=1
    return k
def zoom_at(t):
    intro={'A':(1.14,0.7),'B':(1.0,0.1),'C':(1.28,0.35)}[STY]
    z=intro[0]-(intro[0]-1)*eo(t/intro[1]) if t<intro[1] else 1.0
    if seg_index(t)%2==1 and t>1.0: z=max(z,JUMP)
    for a,b,zz in ZOOMS:
        if a<=t<b: z=max(z,1.0+(zz-1.0)*eo((t-a)/RAMP))
    return z
ANCH=(540,job.get('face_y',760))
def apply_zoom(fr,z,anch=ANCH):
    if abs(z-1)<1e-3: return fr
    nw,nh=int(W*z),int(H*z); big=cv2.resize(fr,(nw,nh),interpolation=cv2.INTER_LINEAR)
    x=max(0,min(nw-W,int(anch[0]*z-anch[0]))); y=max(0,min(nh-H,int(anch[1]*z-anch[1])))
    return big[y:y+H,x:x+W]
_seg=None
def person_alpha(fr):
    global _seg
    if _seg is None:
        _seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=BR['paths']['segmenter_model']),output_confidence_masks=True,output_category_mask=False))
    r=_seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(fr)))
    a=1-np.squeeze(r.confidence_masks[0].numpy_view())
    a=np.clip((a-0.35)/0.3,0,1).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),2.0)
    return a[...,None]
def make_bg():
    if STY=='A':
        g=np.exp(-(((xx-540)/700)**2+((yy-520)/620)**2))
        bg=np.zeros((H,W,3),np.float32)+10; bg+=g[...,None]*np.array([78,60,8],np.float32)
        grid=((xx%96<2)|(yy%96<2)).astype(np.float32)*0.05; bg+=grid[...,None]*255*np.array([1,0.85,0.2])
    elif STY=='B':
        bg=np.zeros((H,W,3),np.float32)+np.array(PAPER,np.float32)
        dots=(((xx%48)-24)**2+((yy%48)-24)**2<5).astype(np.float32)*0.10; bg-=dots[...,None]*120
    else:
        g=np.exp(-(((xx-540)/620)**2+((yy-700)/700)**2))
        bg=np.zeros((H,W,3),np.float32)+6; bg+=g[...,None]*np.array([120,22,14],np.float32)
        stripes=(((xx+yy)%140)<6).astype(np.float32)*0.07; bg+=stripes[...,None]*255*np.array([1,0.25,0.2])
    return np.clip(bg,0,255).astype(np.float32)
BRAND_BG=make_bg()
MARK=BR['mark_text'].upper()
STOCK=BR['paths']['broll_stock_dir']
class Clip:
    def __init__(s,path,inp,a): s.cap=cv2.VideoCapture(path); s.inp=inp; s.a=a; s.pos=None
    def frame(s,t):
        n=int(round((s.inp+(t-s.a))*FPS))
        if s.pos is None or n!=s.pos+1: s.cap.set(cv2.CAP_PROP_POS_FRAMES,n)
        ok,fr=s.cap.read(); s.pos=n
        if not ok:
            tot=int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1; n2=n%tot; s.cap.set(cv2.CAP_PROP_POS_FRAMES,n2); ok,fr=s.cap.read(); s.pos=None
        return grade(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)) if ok else None
PHOTOS=BR['paths'].get('photos',{})
_ph={}
for e in EV:
    if e['type']=='broll': e['clip']=Clip(f"{STOCK}/{e['file']}_1080.mp4",e.get('in',1.0),e['S'])
    if e['type']=='photo' and e['file'] not in _ph: _ph[e['file']]=np.asarray(Image.open(PHOTOS[e['file']]).convert('RGB'))
def kenburns(img,p):
    z=1.0+0.08*eio(p); ih,iw=img.shape[:2]
    cw=int(1080/z*iw/1188); chh=int(cw*16/9)
    x=(iw-cw)//2; y=max(0,min(ih-chh,(ih-chh)//2+int(30*(1-p))))
    return grade(cv2.resize(img[y:y+chh,x:x+cw],(W,H),interpolation=cv2.INTER_AREA))
def zoom_c(fr,z):
    if z<=1.0005: return fr
    nw,nh=int(W*z),int(H*z); big=cv2.resize(fr,(nw,nh)); x=(nw-W)//2; y=(nh-H)//2
    return big[y:y+H,x:x+W]
XF={'A':6/FPS,'B':8/FPS,'C':4/FPS}[STY]
def mix(a,b,k): return (a.astype(np.float32)*(1-k)+b.astype(np.float32)*k).astype(np.uint8)
def transition_in(base,new,t,a0,a1):
    """style-specific transition of `new` over `base` for a window [a0,a1]"""
    kin=clamp((t-a0)/XF); kout=clamp((a1-t)/XF); k=min(kin,kout)
    if k>=1: return new
    if STY=='B':   # clean horizontal wipe with a soft edge
        out=base.copy(); edge=int(W*eio(k)); 
        if kin<1: out[:, :edge]=new[:, :edge]
        else: out[:, W-edge:]=new[:, W-edge:]
        return out
    if STY=='C':   # zoom punch + quick light dip
        z=1.0+0.25*(1-eo(k)); nn=zoom_c(new,z); m=mix(base,nn,eo(k))
        fl=0.22*(1-k); return np.clip(m.astype(np.float32)+255*fl,0,255).astype(np.uint8)
    return mix(base,new,eio(k))

# ---- graphics ----
def g_label(d,s,y=250,a=255):
    f=F(36,'Bold') if STY!='C' else F(40); bw=d.textlength(s,font=f)+56
    if STY=='B':
        rr(d,((W-bw)//2,y,(W+bw)//2,y+64),32,fill=(255,255,255,int(a*0.94))); text_c(d,(W//2,y+32),s,f,INK+(a,))
    else:
        rr(d,((W-bw)//2,y,(W+bw)//2,y+66),33,fill=(0,0,0,int(a*0.72)),outline=ACC+(a,),width=3); text_c(d,(W//2,y+33),s,f,WHITE+(a,))
def g_hook(ov,d,t):
    if t>=HOOK_END+0.25: return
    out=outfade(t,HOOK_END); lines=HOOK['lines'][:3]
    if STY=='A':
        sizes=[(46,'ExtraBold',GOLD),(98,'Black',WHITE),(54,'Black',WHITE)]; y=360
        for k,s in enumerate(lines):
            sz,wt,col=sizes[k]; f=fit(d,s,sz,980,wt); dl=0.07*k
            p=eback(prog(t,dl,0.32)); a=int(255*clamp(prog(t,dl,0.18))*out)
            if a>0:
                lay=Image.new('RGBA',(W,f.size+40),(0,0,0,0)); ld=ImageDraw.Draw(lay)
                text_c(ld,(W//2,(f.size+40)//2),s,f,col+(a,),stroke=6,sf=(0,0,0,a))
                sc=0.7+0.3*p; lay=lay.resize((max(1,int(W*sc)),max(1,int((f.size+40)*sc))),Image.BILINEAR)
                ov.alpha_composite(lay,dest=((W-lay.width)//2,int(y+(f.size+40)*(1-sc)/2)))
            y+=f.size+12
        # gold underline sweep
        q=eo(prog(t,0.25,0.4)); a=int(255*out)
        if q>0: uw=int(420*q); d.rectangle((W//2-uw//2,y+2,W//2+uw//2,y+9),fill=GOLD+(a,))
        y+=22
    elif STY=='B':
        fs=[fit(d,s,(44 if k==0 else 84 if k==1 else 52),830) for k,s in enumerate(lines)]
        hh=sum(f.size+16 for f in fs)+70; p=eo(prog(t,0,0.35)); a=int(255*out)
        y0=int(300-60*(1-p)); x0,x1=70,1010
        rr(d,(x0,y0,x1,y0+hh),34,fill=(255,255,255,int(a*0.96*p)))
        d.rectangle((x0+40,y0+34,x0+48,y0+hh-34),fill=ACC+(int(a*p),))
        y=y0+36
        for k,(s,f) in enumerate(zip(lines,fs)):
            q=eo(prog(t,0.06+0.07*k,0.3)); col=(ACC if k==0 else INK)+(int(a*q),)
            d.text((x0+78+int(30*(1-q)),y),s,font=f,fill=col); y+=f.size+16
        y=y0+hh+18
    else:
        y=330
        for k,s in enumerate(lines):
            f=fit(d,s,(84 if k==0 else 150 if k==1 else 96),980); dl=0.06*k
            p=prog(t,dl,0.16); a=int(255*clamp(p*3)*out)
            if a<=0: y+=f.size+14; continue
            sc=1.0+0.55*(1-eo(p))
            lay=Image.new('RGBA',(W,f.size+50),(0,0,0,0)); ld=ImageDraw.Draw(lay)
            if k==1:
                tw=ld.textlength(s,font=f); ld.rectangle(((W-tw)//2-26,8,(W+tw)//2+26,f.size+42),fill=ACC+(a,))
                text_c(ld,(W//2,(f.size+50)//2),s,f,WHITE+(a,))
            else: text_c(ld,(W//2,(f.size+50)//2),s,f,WHITE+(a,),stroke=7,sf=(0,0,0,a))
            lay=lay.resize((int(W*sc),int((f.size+50)*sc)),Image.BILINEAR)
            ov.alpha_composite(lay,dest=((W-lay.width)//2,int(y-(lay.height-(f.size+50))/2)))
            y+=f.size+30
    if t>=PILL-0.05:
        p=eback(prog(t,PILL-0.05,0.3)); a=int(255*out); pw,ph=int(job.get('pill_w',460)*p),80
        if pw>20:
            x0=(W-pw)//2; y0=y+4; s=job.get('pill_text','3-DAY CHALLENGE')
            if STY=='B': rr(d,(x0,y0,x0+pw,y0+ph),40,fill=ACC+(a,)); fg=WHITE
            elif STY=='C': d.rectangle((x0,y0,x0+pw,y0+ph),fill=WHITE+(a,)); fg=BLACK
            else: rr(d,(x0,y0,x0+pw,y0+ph),40,fill=GOLD+(a,)); fg=BLACK
            if p>0.7: text_c(d,(W//2,y0+ph//2),s,fit(d,s,46,pw-50),fg+(a,))
def g_callout(d,t,a0,a1,s,y=470,size=70):
    if not (a0<=t<a1+0.2): return
    s=CAP(s); out=outfade(t,a1,0.2); p=eback(prog(t,a0,0.28 if STY!='C' else 0.16)); a=int(255*out)
    f=fit(d,s,size if STY!='C' else int(size*1.25),940); tw=d.textlength(s,font=f); bw=int((tw+90)*max(p,0.02)); bh=f.size+50
    if bw<30: return
    x0=(W-bw)//2
    if STY=='A':
        rr(d,(x0,y,x0+bw,y+bh),22,fill=(0,0,0,int(a*0.82)),outline=GOLD+(a,),width=5)
        if p>0.75: text_c(d,(W//2,y+bh//2+2),s,f,GOLD+(a,))
    elif STY=='B':
        rr(d,(x0,y,x0+bw,y+bh),26,fill=(255,255,255,int(a*0.97))); d.rectangle((x0,y+18,x0+10,y+bh-18),fill=ACC+(a,))
        if p>0.75: text_c(d,(W//2+6,y+bh//2+2),s,f,INK+(a,))
    else:
        d.rectangle((x0,y,x0+bw,y+bh),fill=ACC+(a,))
        if p>0.6: text_c(d,(W//2,y+bh//2+2),s,f,WHITE+(a,))
def g_cards(d,t,e,lp):
    if lp<=0: return
    A=lambda v:int(v*lp); cards=e['cards']; n=len(cards)
    ch=140 if n<=3 else (116 if n==4 else (100 if n==5 else 86)); gap=28 if n<=3 else (20 if n<=5 else 14)
    top=e.get('top',330 if n<=3 else (300 if n<=5 else 262))
    if STY=='B': top=e.get('top',300); ch=120 if n<=3 else 96; gap=20 if n<=3 else 12
    if 'title' in e:
        tt_=spec(e.get('title_at',e['s']))
        if t>=tt_:
            p=eback(prog(t,tt_,0.3)); s=CAP(e['title'])
            if STY=='B': f=fit(d,s,54,900); d.text((90,top-78),s,font=f,fill=INK+(A(255*clamp(p)),))
            elif STY=='C':
                f=fit(d,s,int(84*max(p,0.05)),1000); tw=d.textlength(s,font=f); d.rectangle(((W-tw)//2-20,top-120,(W+tw)//2+20,top-120+f.size+26),fill=ACC+(A(255),)); text_c(d,(W//2,top-120+(f.size+26)//2),s,f,WHITE+(A(255),))
            else: f=fit(d,s,int(62*max(p,0.05)),1000); text_c(d,(W//2,top-68),s,f,GOLD+(A(255),),stroke=5,sf=(0,0,0,A(255)))
    shown=sum(1 for cd in cards if t>=spec(cd[2]))
    for k,(num,s,ta) in enumerate(cards):
        ta=spec(ta); s=CAP(s)
        if t<ta: continue
        cur=(k==shown-1)
        if STY=='B':
            p=eo(prog(t,ta,0.3)); y0=top+k*(ch+gap)+int(24*(1-p)); x0,x1=90,990; al=A(255*p)
            rr(d,(x0+4,y0+8,x1+4,y0+ch+8),24,fill=(0,0,0,int(al*0.08)))
            rr(d,(x0,y0,x1,y0+ch),24,fill=(255,255,255,al),outline=(ACC if cur else (225,225,225))+(al,),width=3)
            r_=int(ch*0.32); cx,cy=x0+30+r_,y0+ch//2
            d.ellipse((cx-r_,cy-r_,cx+r_,cy+r_),fill=(ACC if cur else (232,237,250))+(al,)); text_c(d,(cx,cy+1),num,F(int(r_*1.1)),(WHITE if cur else ACC)+(al,))
            f=fit(d,s,52 if n<=3 else 46,x1-x0-2*r_-80); text_c(d,(x0+56+2*r_,cy+1),s,f,INK+(al,),anchor='lm')
        elif STY=='C':
            p=eo(prog(t,ta,0.14)); y0=top+k*(ch+gap); side=1 if k%2==0 else -1; xoff=int((1-p)*900*side)
            x0,x1=80+xoff,1000+xoff; nb=ch
            d.rectangle((x0,y0,x0+nb,y0+ch),fill=ACC+(A(255),)); text_c(d,(x0+nb//2,y0+ch//2+2),num,F(int(ch*0.62)),WHITE+(A(255),))
            d.rectangle((x0+nb,y0,x1,y0+ch),fill=(WHITE if cur else (235,235,235))+(A(255),))
            f=fit(d,s,int(ch*0.52),x1-x0-nb-50); text_c(d,(x0+nb+28,y0+ch//2+2),s,f,BLACK+(A(255),),anchor='lm')
        else:
            p=eback(prog(t,ta,0.35)); y0=top+k*(ch+gap); xoff=int((1-p)*-700); x0,x1=90+xoff,990+xoff
            rr(d,(x0,y0,x1,y0+ch),26,fill=(0,0,0,A(215)),outline=(GOLD if cur else (90,90,90))+(A(255),),width=5)
            r_=int(ch*0.36); cx,cy=x0+24+r_,y0+ch//2
            d.ellipse((cx-r_,cy-r_,cx+r_,cy+r_),fill=GOLD+(A(255),)); text_c(d,(cx,cy+1),num,F(int(r_*1.2)),(0,0,0,A(255)))
            f=fit(d,s,56 if n<=3 else 48,x1-x0-2*r_-60); text_c(d,(x0+48+2*r_,cy+1),s,f,WHITE+(A(255),),anchor='lm')
def g_stack(d,t,e,lp):
    if lp<=0: return
    A=lambda v:int(v*lp); y=e.get('y',330)
    for k,(s,ta) in enumerate(e['cards']):
        ta=spec(ta); s=CAP(s)
        f=fit(d,s,(72 if k==0 else 58) if STY!='C' else (96 if k==0 else 74),860); bh=f.size+56
        if t>=ta:
            p=eback(prog(t,ta,0.3 if STY!='C' else 0.15)); tw=d.textlength(s,font=f); bw=int((tw+90)*max(p,0.02))
            if bw>40:
                x0=(W-bw)//2
                if STY=='A':
                    bg,fg,ol=(GOLD,BLACK,BLACK) if k==0 else (BLACK,WHITE,GOLD)
                    rr(d,(x0,y,x0+bw,y+bh),24,fill=bg+(A(240),),outline=ol+(A(255),),width=5)
                elif STY=='B':
                    bg,fg=(ACC,WHITE) if k==0 else (WHITE,INK); rr(d,(x0,y,x0+bw,y+bh),28,fill=bg+(A(248),))
                else:
                    bg,fg=(ACC,WHITE) if k==0 else (WHITE,BLACK); d.rectangle((x0,y,x0+bw,y+bh),fill=bg+(A(255),))
                if p>0.7: text_c(d,(W//2,y+bh//2+2),s,f,fg+(A(255),))
        y+=bh+24
def g_link(d,t,e):
    a0,a1=e['S'],e['E']
    if not (a0<=t<a1+0.2): return
    out=outfade(t,a1,0.2); a=int(255*out); p=eback(prog(t,a0,0.3)); s=CAP(e.get('text','CLICK THE LINK BELOW')); f=fit(d,s,58 if STY!='C' else 76,800)
    tw=d.textlength(s,font=f); bw=int((tw+150)*max(p,0.02)); bh=112; y=e.get('y',470)
    if bw<40: return
    x0=(W-bw)//2
    if STY=='A': rr(d,(x0,y,x0+bw,y+bh),56,fill=GOLD+(a,),outline=(0,0,0,a),width=5); fg=BLACK
    elif STY=='B': rr(d,(x0,y,x0+bw,y+bh),56,fill=ACC+(a,)); fg=WHITE
    else: d.rectangle((x0,y,x0+bw,y+bh),fill=ACC+(a,)); fg=WHITE
    if p>0.75:
        text_c(d,(W//2-30,y+bh//2+2),s,f,fg+(a,))
        bob=int(8*math.sin((t-a0)*9)); ax=x0+bw-70; ay=y+bh//2+bob
        d.polygon([(ax-20,ay-14),(ax+20,ay-14),(ax,ay+18)],fill=fg+(a,)); d.rectangle((ax-7,ay-34,ax+7,ay-12),fill=fg+(a,))
def g_outro(ov,d,t,a0):
    if t<a0: return
    p=eback(prog(t,a0,0.35)); a=int(255*clamp(prog(t,a0,0.2))); sub=job.get('outro_sub',BR['default_outro_sub'])
    if STY=='A':
        text_c(d,(W//2,470),MARK,F(int(96*max(p,0.05))),GOLD+(a,),stroke=7,sf=(0,0,0,a))
        text_c(d,(W//2,560),sub,F(40,'ExtraBold'),WHITE+(a,),stroke=4,sf=(0,0,0,a))
    elif STY=='B':
        bw=int(760*max(p,0.02)); x0=(W-bw)//2
        rr(d,(x0,400,x0+bw,620),36,fill=(255,255,255,int(a*0.97)))
        if p>0.7:
            text_c(d,(W//2,478),MARK,F(78),INK+(a,)); d.ellipse((W//2-6,530,W//2+6,542),fill=GOLD+(a,))
            text_c(d,(W//2,578),sub,F(38,'Bold'),ACC+(a,))
    else:
        f=F(int(150*max(p,0.05))); text_c(d,(W//2,470),MARK,f,WHITE+(a,),stroke=8,sf=(0,0,0,a))
        tw=d.textlength(sub,font=F(56)); d.rectangle(((W-tw)//2-22,560,(W+tw)//2+22,640),fill=ACC+(a,)); text_c(d,(W//2,601),sub,F(56),WHITE+(a,))
def g_brandmark(d,t):
    """small persistent brand mark (all styles), top-right, gold dot keeps brand consistent"""
    if t<3.3 or t>DUR-2.0: return
    a=int(200*clamp((t-3.3)/0.4)); s=MARK; f=F(26,'ExtraBold') if STY!='C' else F(30)
    tw=d.textlength(s,font=f); x1=W-70; x0=x1-tw-34; y=150
    if STY=='B':
        rr(d,(x0-18,y-6,x1+18,y+38),22,fill=(255,255,255,int(a*0.92)))
        d.ellipse((x0,y+9,x0+14,y+23),fill=GOLD+(a,)); d.text((x0+24,y+16),s,font=f,fill=INK+(a,),anchor='lm')
    else:
        d.ellipse((x0,y+9,x0+14,y+23),fill=GOLD+(a,)); d.text((x0+24,y+16),s,font=f,fill=WHITE+(a,),anchor='lm',stroke_width=2,stroke_fill=(0,0,0,int(a*0.6)))

def win(e,t,tail=0.0): return e['S']<=t<e['E']+tail
SPLIT_CY=job.get('split_crop_y',330)
rd=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i','base_cut.mov','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
TEST=[float(x) for x in os.environ.get('TEST_T','').split(',') if x]
if TEST: rd=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(max(0,min(TEST)-0.6)),'-i','base_cut.mov','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
T0=max(0,min(TEST)-0.6) if TEST else 0
enc=None if TEST else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','12','-threads','3','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
n=0; fsz=W*H*3; BAR={'A':(0,9),'B':(0,8),'C':(0,12)}[STY]
while True:
    buf=rd.stdout.read(fsz)
    if len(buf)<fsz: break
    t=T0+n/FPS
    if TEST and t>max(TEST)+0.05: break
    src=grade(np.frombuffer(buf,np.uint8).reshape(H,W,3))
    fr=apply_zoom(src,zoom_at(t))
    lay_p={}
    for e in EV:
        if e['type']=='layout' and e['S']<=t<e['E']+0.28:
            lp=eio(prog(t,e['S'],0.33)) if t<e['E'] else 1-eio(prog(t,e['E'],0.28)); lay_p[id(e)]=lp
            if STY=='B':   # split screen: paper panel with cards on top, speaker in a rounded window below
                RX0,RY0,RX1,RY1=162,790,918,1500; CY0,CY1=SPLIT_CY,SPLIT_CY+1014
                q=lp; x0=int(RX0*q); y0=int(RY0*q); x1=int(W+(RX1-W)*q); y1=int(H+(RY1-H)*q)
                sy0=int(CY0*q); sy1=int(H+(CY1-H)*q)
                out=BRAND_BG.astype(np.uint8).copy()
                wimg=cv2.resize(src[sy0:sy1],(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
                rad=int(36*q)
                if rad>1:
                    m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.rectangle(m,(rad,0),(x1-x0-rad,y1-y0),255,-1); cv2.rectangle(m,(0,rad),(x1-x0,y1-y0-rad),255,-1)
                    for cx_,cy_ in [(rad,rad),(x1-x0-rad-1,rad),(rad,y1-y0-rad-1),(x1-x0-rad-1,y1-y0-rad-1)]: cv2.circle(m,(cx_,cy_),rad,255,-1,lineType=cv2.LINE_AA)
                    mk=(m.astype(np.float32)/255)[...,None]
                    sh=cv2.GaussianBlur(np.pad(m,30),(0,0),14).astype(np.float32)/255*0.18*q
                    ys,xs=y0-30+10,x0-30
                    reg=out[max(0,ys):ys+sh.shape[0],max(0,xs):xs+sh.shape[1]].astype(np.float32)
                    s_=sh[max(0,-ys):max(0,-ys)+reg.shape[0],max(0,-xs):max(0,-xs)+reg.shape[1]][...,None]
                    out[max(0,ys):ys+sh.shape[0],max(0,xs):xs+sh.shape[1]]=(reg*(1-s_)).astype(np.uint8)
                    out[y0:y1,x0:x1]=(out[y0:y1,x0:x1].astype(np.float32)*(1-mk)+wimg.astype(np.float32)*mk).astype(np.uint8)
                else: out[y0:y1,x0:x1]=wimg
                fr=out
            else:
                al=person_alpha(src); sc=1-(0.30 if STY=='A' else 0.18)*lp; nw,nh=int(W*sc),int(H*sc); x0=(W-nw)//2; y0=H-nh
                bgm=src.astype(np.float32)*(1-lp)+BRAND_BG*lp
                ps=cv2.resize(src,(nw,nh),interpolation=cv2.INTER_AREA).astype(np.float32); pa=cv2.resize(al,(nw,nh))[...,None]
                bgm[y0:y0+nh,x0:x0+nw]=bgm[y0:y0+nh,x0:x0+nw]*(1-pa)+ps*pa
                fr=np.clip(bgm,0,255).astype(np.uint8)
        if e['type']=='cta' and e['S']<=t<e['E']+0.25:
            cp=eio(prog(t,e['S'],0.3)) if t<e['E'] else 1-eio(prog(t,e['E'],0.25)); lay_p[id(e)]=cp
            al=person_alpha(fr)
            small=cv2.resize(fr,(W//6,H//6)); bl=cv2.resize(cv2.GaussianBlur(small,(0,0),5),(W,H)).astype(np.float32)
            tint={'A':(bl*0.45+np.array([30,22,0],np.float32)),'B':(bl*0.62+np.array(PAPER,np.float32)*0.36),'C':(bl*0.35+np.array([70,8,4],np.float32))}[STY]
            comp=tint*(1-al)+fr.astype(np.float32)*al
            fr=np.clip(fr.astype(np.float32)*(1-cp)+comp*cp,0,255).astype(np.uint8)
    for e in EV:
        if e['type']=='photo' and win(e,t):
            p=(t-e['S'])/(e['E']-e['S']); fr=transition_in(fr,kenburns(_ph[e['file']],p),t,e['S'],e['E'])
        if e['type']=='broll' and win(e,t):
            br=e['clip'].frame(t)
            if br is not None:
                br=zoom_c(br,1.08-0.08*eo((t-e['S'])/0.6)); fr=transition_in(fr,br,t,e['S'],e['E'])
    # style C: tiny light dip on hard punch moments (job 'flash' list)
    if STY=='C':
        for ft in job.get('flash',[]):
            ft=spec(ft)
            if 0<=t-ft<2/FPS: fr=np.clip(fr.astype(np.float32)*0.75+64,0,255).astype(np.uint8)
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    # top legibility gradient for hook (A, C)
    g_hook(ov,d,t)
    g_brandmark(d,t)
    for e in EV:
        ty=e['type']
        if ty=='callout': g_callout(d,t,e['S'],e['E'],e['text'],e.get('y',470),e.get('size',70))
        elif ty=='layout': g_cards(d,t,e,lay_p.get(id(e),0))
        elif ty=='cta': g_stack(d,t,e,lay_p.get(id(e),0))
        elif ty=='link': g_link(d,t,e)
        elif ty=='outro': g_outro(ov,d,t,e['S'])
        elif ty=='photo' and win(e,t) and (e.get('label') or BR.get('photo_label')): g_label(d,e.get('label') or BR['photo_label'],e.get('label_y',250),int(255*clamp(min((t-e['S'])/0.2,(e['E']-t)/0.2))))
    bb=ov.getbbox()
    if bb:
        x0,y0,x1,y1=max(0,bb[0]-40),max(0,bb[1]-40),min(W,bb[2]+40),min(H,bb[3]+50)
        crop=ov.crop((x0,y0,x1,y1)); shk={'A':120,'B':50,'C':90}[STY]; a=crop.split()[3].point(lambda v:int(v*shk/255))
        sh=Image.new('RGBA',crop.size,(0,0,0,0)); sh.putalpha(a); sh=sh.filter(ImageFilter.GaussianBlur(14 if STY!='C' else 8))
        comp=Image.new('RGBA',crop.size,(0,0,0,0)); comp.alpha_composite(sh,dest=(0,6)); comp.alpha_composite(crop)
        arr=np.asarray(comp,dtype=np.float32); al=arr[...,3:4]/255
        reg=fr[y0:y1,x0:x1].astype(np.float32); fr=fr.copy(); fr[y0:y1,x0:x1]=(reg*(1-al)+arr[...,:3]*al).astype(np.uint8)
    else: fr=fr.copy()
    b0,bh=BAR; fr[b0:b0+bh,:]=(fr[b0:b0+bh,:].astype(np.float32)*0.5).astype(np.uint8); fr[b0:b0+bh,:int(W*t/DUR)]=ACC
    if TEST:
        for tt_ in TEST:
            if abs(t-tt_)<0.5/FPS: Image.fromarray(fr).save(f'test_{tt_:05.2f}.png')
        n+=1; continue
    enc.stdin.write(np.ascontiguousarray(fr).tobytes()); n+=1
    if n%300==0: print(f't={t:.1f}',flush=True)
rd.terminate()
if enc: enc.stdin.close(); enc.wait()
print('done',n)
