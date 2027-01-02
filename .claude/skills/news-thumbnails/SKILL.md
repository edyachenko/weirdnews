---
name: news-thumbnails
description: Makes YouTube thumbnails for Weird News USA from real freeze-frames - picking the frame, the hook, the sunburst style, A/B/C variants, phone-size check. Use for «превʼю», «превʼюшки», «обкладинка», «thumbnail», Test & Compare, or low CTR.
---

# News thumbnails

Local and free. **The face is always a real frame of the real person, never generated or AI-retouched** (CLAUDE.md rule 5).

## Default style: sunburst

Red rays, cut-out person with a white outline, a huge two-line hook, series badge. Not a proven winner: on 2027-01-02 no live video with real traffic used it (ep. 7 carries "THE STUPIDEST THINGS.", not "YOU'D CLAP?!").

**Monthly countdowns, variant A (since 2027-01): big face + format.** `2_пайплайн/pipeline/thumb_bigface.py`, spec `4_доки/channel/thumb_specs/bigface.json`: the face fills the right half, the left says "TRUMP'S / DUMBEST / <MONTH>" with a year tag. A viewer who knows nothing understands it. B and C carry event hooks. Mind the run order: preview with `--out <scratch folder>` first; lines with `copy` in the spec are older covers and are not rendered.

1. **Frame.** Take 6–10 candidates from the 2–3 strongest SOTs, not only from story #1. Best: big face, open expression, eyes visible, hands or a gesture. The funniest reaction beats the most on-topic one. No frame that makes someone look ill or hurt.
   ```bash
   python3 .claude/skills/fair-use-footage/scripts/contact_sheet.py folder <clips_dir> sheet.jpg
   ffmpeg -ss <t> -i <clip.mp4> -frames:v 1 -q:v 2 4_доки/channel/thumb_frames/<NN>_<what>.jpg
   ```
   Crop away the source's lower-third text. Frames live in `thumb_frames/` so a thumbnail can be rebuilt on any machine.
2. **Spec.** Copy an episode block in `4_доки/channel/thumb_specs/promise_vs_fact.json`; keep one spec file per series.
3. **Render.** macOS with Xcode command line tools (the cutout uses Apple Vision):
   ```bash
   uv run --project ~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo python 2_пайплайн/pipeline/thumb_sunburst.py --spec 4_доки/channel/thumb_specs/<file>.json --only <NN>
   ```
4. **Check at phone size.** Work on copies in a scratch folder; the script writes extra files next to the images:
   ```bash
   python3 .claude/skills/news-thumbnails/scripts/prepare_thumbnails.py <scratch folder with the variants>
   ```

## Hook

- 2–4 words, two lines, readable at 246 px. White line sets up, yellow line hits.
- It is a question or a contrast: "$2 GAS? / NOW $4.48".
- It does not repeat the title (exception: variant A of a monthly countdown names the format on purpose). Words in quotation marks must be his exact words.
- A number must be in `research.json`. In the neutral series ask or compare, do not mock.

## Three variants for Test & Compare

They test **different ideas**, not colours: different hook, and if possible a different frame. Order them by your expectation and say why in one line.

## Neighbours must differ

On the channel page thumbnails stand side by side. Keep the badge, the tag and the font. Change the person's pose, the side, the hook type and sometimes the background, so neighbours do not look like one template. A winning recipe returns later, it does not repeat every time.

## Gate

- [ ] Hook and person clear in one glance at phone size.
- [ ] Bottom-right corner has no text (YouTube puts the duration there).
- [ ] No leftover source text, no outline fringe, no cut-off chin or hands.
- [ ] Spelling, number and date checked against the source.
- [ ] 1280×720, under 2 MB; saved as `thumbnail.jpg`, `_B`, `_C` in `3_продакшн/<folder>/`.

General composition theory (depth, light, one bright point), useful for non-sunburst covers: `references/composition.md`.
