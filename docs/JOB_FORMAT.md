# job.json format

`job.json` lives in each work folder and drives `prep_cuts.py`, `render_premium.py` and `finish_premium.py`. See `examples/job.example.json`.

## Word references

```
"s:12"        start of word 12 (index from show_words.py)
"e:30+0.2"    end of word 30 plus 0.2 s
12.5          plain number = seconds on the OUTPUT (cut) timeline
```

## Top-level fields

| Field | Meaning |
|---|---|
| src | absolute path of the raw video |
| title, slug | display title and output folder/file prefix |
| style | A, B or C |
| amap | audio stream map, default `0:a:0` |
| face_y | y pixel of the speaker's face (anchor for zooms), default 760 |
| hook | {lines:[up to 3 lines], end: word ref where the hook title leaves, pill: word ref where the pill appears}; pill text from `pill_text` |
| outro_sub | sub-line on the end card (defaults to brand-config default_outro_sub) |
| fixes | {"wordIndex": "replacement"}; an empty string merges the word into the previous one |
| drop_src | [[start_s, end_s]] source ranges to remove (false starts, repeats) |
| zooms | [[start, end, scale]] emphasis punch-ins |
| flags | list of claims/risks for a human reviewer (written to notes.md) |
| source_name, confirm | text for notes.md |

## Event types (job.events)

| type | Fields | Result |
|---|---|---|
| callout | s, e, text, size, y | emphasised text on screen |
| layout | s, e, title, title_at, cards [[number, text, start]] | list section (cards with the speaker cut out, or split screen in style B) |
| cta | s, e, cards [[text, start]] | closing offer stack |
| link | s, e, text | pill such as "MESSAGE THIS PAGE" (never a URL until your automation is live) |
| broll | file, s, e, in | stock clip `<broll_stock_dir>/<file>_1080.mp4` |
| photo | file, s, e, label | owned photo from `paths.photos`, with a label such as the event and place |
| outro | s | brand end card |
