#!/usr/bin/env python3
"""show_words.py <workdir> : print every word of cut.json with its index and output time.

Use the indexes in job.json: "s:12" = start of word 12, "e:30+0.2" = end of word 30 plus 0.2 s.
Run prep_cuts.py first so cut.json exists. Spot transcription mistakes here and add them to job.json "fixes".
"""
import json, sys
c = json.load(open(sys.argv[1] + "/cut.json"))
line = []
for i, w in enumerate(c["words"]):
    line.append(f"{i}:{w['word']}")
    if len(line) == 8:
        print(f"[{c['words'][i-7]['s']:6.2f}s] " + "  ".join(line)); line = []
if line: print("  ".join(line))
print(f"\nOutput duration {c['duration']:.2f}s, {len(c['segments'])} segments, {len(c['words'])} words")
