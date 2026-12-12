import re
# caption spelling fixes for known whisper mis-hearings of names/brands; the speaker's words are otherwise kept as spoken
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brandcfg import load_brand
PAIRS = [tuple(p) for p in load_brand()['name_fixes']]   # [[regex, replacement], ...] from brand-config.json
def fix_core(core):
    for p, r in PAIRS:
        if re.fullmatch(p, core, flags=re.I): return r
    return None
def fix_words(words):
    out = []
    for w in words:
        w = dict(w); w['w'] = w['w'].strip()
        if out and re.match(r"^[,.%']|^n't", w['w']): out[-1]['w'] += w['w']; out[-1]['e'] = w['e']; continue
        if w['w']: out.append(w)
    i = 0
    while i < len(out):
        for span in (3, 2, 1):
            if i + span > len(out): continue
            seg = ' '.join(x['w'].strip() for x in out[i:i+span])
            lead = re.match(r"^[\"'(]*", seg).group(0)
            m = re.search(r"('s|s')?[\"'),.!?;:]*$", seg[len(lead):]); tail = m.group(0) if m else ''
            core = seg[len(lead):len(seg)-len(tail)] if tail else seg[len(lead):]
            f = fix_core(core)
            if f and f != core:
                out[i] = {'w': lead + f + tail, 's': out[i]['s'], 'e': out[i+span-1]['e']}
                del out[i+1:i+span]
                break
        i += 1
    return out
