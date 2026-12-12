#!/usr/bin/env python3
"""render30.py <clip.json> <out.mp4> : light 30-second reel renderer (styles A/B/C).
Audio is only cut (atrim/concat at dead-air trims); no gain, EQ or music."""
import json, sys, os, re, subprocess, math

import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from brandcfg import load_brand, ass_col, ff_col
BR = load_brand(); RC = BR['reels30']; R = BR['paths']['reels_dir']
from fixes import fix_words
c = json.load(open(sys.argv[1])); OUT = sys.argv[2]
src = c['path']; STY = c['style']; W, H = 1080, 1920
words = [w for w in c['words'] if w['s'] >= c['in'] - 0.05 and w['e'] <= c['out'] + 0.05]
words = fix_words(words)
for a_, b_ in c.get('repl', []):
    if ' ' in a_:
        p0, p1 = a_.split(' ', 1)
        for k in range(len(words) - 1):
            if words[k]['w'] == p0 and words[k + 1]['w'].startswith(p1):
                words[k] = {'w': b_ + words[k + 1]['w'][len(p1):], 's': words[k]['s'], 'e': words[k + 1]['e']}; words[k + 1]['w'] = ''
        words = [w for w in words if w['w']]
    else:
        for w in words:
            if w['w'] == a_ or w['w'].rstrip(',.!?') == a_: w['w'] = w['w'].replace(a_, b_)
for w in words: w['w'] = re.sub(r"[^\x00-\x7F\u2019\u2018\u201c\u201d\u2013\u2014]", '', w['w'])
words = [w for w in words if w['w'].strip()]
# ---- dead-air trims: split where the gap between words > 0.55 s
segs = []; a = max(0, c['in'] - 0.08); prev = None
for w in words:
    if prev and w['s'] - prev['e'] > 0.55:
        segs.append([a, prev['e'] + 0.14]); a = w['s'] - 0.10
    prev = w
segs.append([a, min(c['out'] + 0.30, c['src_dur'] - 0.05)])
segs = [s for s in segs if s[1] - s[0] > 0.2]
TAIL = 1.2  # hold for the end tag if speech ends right at the cut
def tmap(t):
    acc = 0
    for s, e in segs:
        if t < s: return acc
        if t <= e: return acc + (t - s)
        acc += e - s
    return acc
SPEECH = sum(e - s for s, e in segs)
DUR = SPEECH
# ---- style
CA, CB, CC = [ass_col(BR['styles'][k]['accent_hex']) for k in 'ABC']
ACC = {'A': CA + '&', 'B': CB + '&', 'C': CC + '&'}[STY]  # ASS colours are BGR
FONT = BR['styles'][STY]['ass_font']
CAPY = {'A': 1380, 'B': 1420, 'C': 1250}[STY]
FS = {'A': 88, 'B': 78, 'C': 118}[STY]
NW = {'A': 3, 'B': 4, 'C': 2}[STY]
def up(s): return s if STY == 'B' else s.upper()
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'
def esc(s): return s.replace('{', '(').replace('}', ')').replace('\\', '')
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT},{FS},&H00FFFFFF,&H00FFFFFF,{'&H00141414' if STY=='B' else '&H00000000'},&H64000000,0,0,0,0,100,100,{1 if STY!='C' else 2},0,1,{0 if STY=='B' else 7},{0 if STY=='B' else 3},5,60,60,0
Style: CapBox,{FONT},{FS},&H00161616,&H00161616,&H00F7F4EF,&H00F7F4EF,0,0,0,0,100,100,0,0,3,18,0,5,60,60,0
Style: Hook,{FONT},{ {'A':84,'B':74,'C':112}[STY] },{CA if STY=='A' else '&H00FFFFFF'},&H00FFFFFF,{ {'A':'&H00000000','B':CB,'C':CC}[STY] },{ {'A':'&H00000000','B':CB,'C':CC}[STY] },0,0,0,0,100,100,1,0,3,26,0,5,70,70,0
Style: Tag,{FONT},44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,3,2,5,40,40,0
Style: End,{FONT},58,{'&H00000000' if STY=='A' else '&H00FFFFFF'},&H00FFFFFF,{ {'A':CA,'B':CB,'C':CC}[STY] },{ {'A':CA,'B':CB,'C':CC}[STY] },0,0,0,0,100,100,1,0,3,22,0,5,60,60,0

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
# captions: chunks
chunks = []; cur = []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    brk = len(cur) >= NW or re.search(r'[.,!?;:]$', w['w']) or (nxt and nxt['s'] - w['e'] > 0.35) or not nxt
    if brk: chunks.append(cur); cur = []
srt = []
for k, ch in enumerate(chunks):
    cs = tmap(ch[0]['s']); ce = tmap(ch[-1]['e'])
    nxt_s = tmap(chunks[k + 1][0]['s']) if k + 1 < len(chunks) else ce + 0.3
    ce = min(max(ce, cs + 0.25), nxt_s) if nxt_s - ce < 0.35 else ce
    toks = [esc(up(re.sub(r'\s+', ' ', w['w']))) for w in ch]
    srt.append((cs, ce, ' '.join(re.sub(r'\s+', ' ', w['w']) for w in ch)))
    pos = f'\\an5\\pos(540,{CAPY})'
    for j, w in enumerate(ch):
        a_ = tmap(w['s']) if j else cs
        b_ = tmap(ch[j + 1]['s']) if j + 1 < len(ch) else ce
        if b_ <= a_: continue
        parts = []
        for q, tk in enumerate(toks):
            parts.append((('{\\c' + ACC + '}') + tk + '{\\c&H00FFFFFF&}') if (q == j and STY != 'B') else ((('{\\c' + ACC + '}') + tk + '{\\c&H00161616&}') if (q == j) else tk))
        pop = '\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)' if (j == 0 and STY == 'C') else ''
        style = 'CapBox' if STY == 'B' else 'Cap'
        ev.append(f'Dialogue: 1,{ts(a_)},{ts(b_)},{style},,0,0,0,,{{{pos}{pop}}}' + ' '.join(parts))
# hook title
hook = esc(up(c['hook']))
HY = {'A': 470, 'B': 430, 'C': 520}[STY]
ev.append(f'Dialogue: 3,{ts(0)},{ts(min(2.7, DUR-1))},Hook,,0,0,0,,{{\\an5\\pos(540,{HY})\\fad(80,180)\\fscx92\\fscy92\\t(0,160,\\fscx100\\fscy100)\\q0}}' + hook)
# brand mark + optional label
mark = (BR['personal_brand_mark'] if c.get('brand') == 'personal' else BR['mark_text']).upper()
ev.append(f'Dialogue: 2,{ts(0)},{ts(DUR)},Tag,,0,0,0,,{{\\an8\\pos(540,96)\\fs34\\alpha&H40&}}' + mark)
if c.get('label'):
    ev.append(f'Dialogue: 2,{ts(0.1)},{ts(3.2)},Tag,,0,0,0,,{{\\an5\\pos(540,{HY+150})\\fad(120,200)}}' + esc(c['label']))
# end tag (max 1.5 s)
ev.append(f'Dialogue: 4,{ts(DUR-1.45)},{ts(DUR)},End,,0,0,0,,{{\\an5\\pos(540,1640)\\fad(120,0)}}' + (BR['cta_text'].upper() if STY != 'B' else BR['cta_text']))
os.makedirs(os.path.join(R, 'jobs'), exist_ok=True)
assp = os.path.join(R, 'jobs', re.sub(r'[^A-Za-z0-9_-]', '_', os.path.basename(OUT)[:-4]) + '.ass')
open(assp, 'w').write(hdr + '\n'.join(ev) + '\n')
with open(OUT[:-4] + '.srt', 'w') as f:
    for i, (a_, b_, t) in enumerate(srt, 1):
        def st(x): return f'{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round((x%1)*1000))%1000:03d}'
        f.write(f'{i}\n{st(a_)} --> {st(b_)}\n{t}\n\n')
# ---- ffmpeg graph
vert = c['h'] >= c['w']
_pr = subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index,codec_name','-of','csv=p=0',src],capture_output=True,text=True).stdout.split()
AIDX = next((l.split(',')[0] for l in _pr if len(l.split(','))>1 and l.split(',')[1] not in ('','unknown','none')), None)
if AIDX is None: print('no decodable audio'); sys.exit(2)
ZB = {'A': [1.0, 1.07], 'B': [1.0, 1.035], 'C': [1.04, 1.13]}[STY]
fc = []
BASE = max(0.0, segs[0][0] - 1.0)
for i, (s, e) in enumerate(segs):
    z = ZB[i % 2]; d = e - s; s -= BASE; e -= BASE
    push = {'A': 0.035, 'B': 0.02, 'C': 0.05}[STY]
    if vert:
        fr = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    else:
        fr = f"split[bg{i}][fg{i}];[bg{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2[bb{i}];[fg{i}]scale={W}:-2[ff{i}];[bb{i}][ff{i}]overlay=0:(H-h)/2-120"
    zf = f"scale=w='trunc({W}*{z}*(1+{push}*t/{d:.3f})/2)*2':h='trunc({H}*{z}*(1+{push}*t/{d:.3f})/2)*2':eval=frame,crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.38"
    fc.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,fps=30,{fr},{zf},setsar=1[v{i}]")
    fc.append(f"[0:{AIDX}]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{i}]")
n = len(segs)
fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[vc][ac]')
acc_rgb = ff_col(BR['styles'][STY]['accent_hex'])
fc.append(f"color=c={acc_rgb}:s={W}x12:r=30:d={DUR:.3f}[bar]")
fc.append(f"[vc][bar]overlay=x='-w+w*t/{DUR:.3f}':y=0:eval=frame:shortest=1[vb]")
fc.append(f"[vb]ass='{assp}':fontsdir='{BR["paths"]["fonts_dir"]}'[vo]")
cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{BASE:.3f}', '-i', src, '-filter_complex', ';'.join(fc), '-map', '[vo]', '-map', '[ac]',
       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
       '-movflags', '+faststart', '-t', f'{DUR:.3f}', OUT]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode: print(r.stderr[-3000:]); sys.exit(1)
json.dump({'segs': segs, 'dur': DUR}, open(OUT[:-4] + '.segs.json', 'w'))
print('ok', OUT, round(DUR, 2), len(segs))
