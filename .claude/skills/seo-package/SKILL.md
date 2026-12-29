---
name: seo-package
description: Writes and checks the YouTube SEO package (seo.md) of a Weird News USA episode - titles, short description, chapters, tags, pinned comment, optional keyword research. Use for «сеопакет», «опис до відео», «теги», «назви», «чаптери», or before any upload.
---

# SEO package

Method, limits and the description template: `4_доки/docs/seo-playbook.md`. Read it first. This file is the procedure.
Newest good example: `3_продакшн/14_Promise_vs_Fact_Economy/seo.md`. All edits live in `seo.md` of the episode, not in chat.

## 1. Search or browse?

| Episode | Traffic | Action |
|---|---|---|
| About one searched event or question ("gas prices", "birthright citizenship") | search | check demand, put the phrase people type first in title 1 |
| Monthly countdown | browse + search on the #1 story | no keyword tool needed; title 1 = the #1 event, title 2 = series name |

Checking demand: YouTube search autocomplete for the phrase, and the views and dates of recent videos on it. If an Ahrefs connector is available and the
owner agrees to spend units: matching terms with volume ≥1000 and difficulty ≤20. Its volume is Google search, a proxy for YouTube. Do not loop many seeds.

## 2. Write

1. Chapter times come from the final file's beats (`render/manifest.json` or `ffprobe`), never estimates. First is `00:00`, each ≥10 s.
2. Three titles that test different ideas: search phrase, series, curiosity. A title does not repeat the thumbnail text; together they tell one story.
3. Description: hook → chapters → one source per story → one Footage line → one question → 3 hashtags. ≤2000 characters.
4. 8–10 tags, ≤200 characters.
5. Pinned comment: one real question about this episode, answerable with a number or a word. It is posted from the channel itself.
6. `Notes (not for YouTube)`: figures not confirmed at the primary source, own calculations, SOT endings to check by ear. The owner reads this before upload.
7. Every number in the title, description and thumbnail must exist in `research.json`.

## 3. Check

```bash
python3 .claude/skills/seo-package/scripts/check_seo.py                       # all episodes
python3 .claude/skills/seo-package/scripts/check_seo.py 3_продакшн/<folder>   # one
```

It checks YouTube limits, chapters against the real video length (when the .mp4 is on disk), the length of tags, and the thumbnail files. Fix every FAIL.

## 4. After release

At day 2 and day 7 write into `4_доки/research/results.md`: views, impressions, CTR, average view duration, retention at 0:30, where people leave.
Low CTR with good impressions → thumbnail or title. Early drop → the first 30 seconds. Change one thing at a time. Deeper reading: `youtube-channel-analytics`.
