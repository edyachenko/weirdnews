---
name: episode-qa
description: Checks a Weird News USA episode before it goes to the owner - repeated clips, static shots, mismatched footage, length, audio, plates and facts. Use after every render, before saying an episode is ready, or when the owner says «кліпи повторюються», «виглядає дешево», «перевір відео», «кадр застиг», «звук їде».
---

# Episode QA

`verify.py` proves the numbers. It does not see a dull, repeated or wrong shot. Do both.

## 1. Before the render (cheap, catches most problems)

```bash
python3 .claude/skills/episode-qa/scripts/check_beats.py 1_робочі/episodes/<slug>
```

Reports: a clip used twice, narration without enough footage, excerpts over 5.0 s, too many from one source, host beats over 35 words, missing files.
`FAIL` must be fixed. `WARN` must be looked at.

Picture rules, learned on this and the owner's other channels:

- **The viewer sees a clip once.** Another zoom, speed or crop does not make it new. Repeats make the whole video look cheap.
- **Show what is named in this sentence.** Ask "what did the host just name?", not "which clip is free?".
- Two clips from one shot look like a repeat. Put them in different stories or crop one much tighter.
- A new picture every 2–4 s under narration. A static chart or photo is a freeze to the viewer and to `verify.py`: use moving footage and put the number on a plate.
- Intro and outro visuals must be longer than their speech, with one clip to spare.
- Not enough footage? Find another outlet's angle first. Shorten the line second. Never loop.

## 2. After the render

- [ ] `verify.py` passes: real ≥85%, SOT ≥25%, longest ≤5.0 s, 0 freezes outside SOT, drift ≈0.
- [ ] Length 8–10 min for a new episode, unless the owner agreed otherwise.
- [ ] Number of transitions = stories + 1, then the Biden end.
- [ ] Contact sheet of the finished file, looked at by eye: heads cut off, plates over captions, a wrong person, a foreign watermark.
- [ ] Every plate's number and date equals the source in `research.json`.
- [ ] Plates and captions do not cover each other or an outlet's logo.
- [ ] Every SOT caption equals the spoken words; no clipped last word.
- [ ] Music only under the host, never under a SOT, transition or the Biden end (`music_mix.py` prints this).
- [ ] Loudness: `ffmpeg -i <file> -af ebur128=peak=true -f null -` → about −14 LUFS, true peak ≤ −1 dBTP. Report the numbers; do not re-encode for a small miss.
- [ ] `check_seo.py` passes (skill `seo-package`).

## 3. Independent reviewer

For a finished episode, start one cheap subagent (Haiku). Give it the owner's requirements, the file paths and the expected result.
It edits nothing and answers per requirement: FIXED / NOT FIXED / CANNOT VERIFY, with evidence. Its findings are claims: check each one.

## 4. Report to the owner

Short, in Ukrainian: what was checked, what was found, what was **not** checked (for example, audio by ear), confidence.
Never write "ready" for something that was not looked at.
