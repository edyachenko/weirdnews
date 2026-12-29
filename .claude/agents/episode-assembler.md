---
name: episode-assembler
description: Renders a Weird News USA episode from finished story folders (all DONE) with the existing pipeline, verifies it, and produces phone/YouTube copies. No searching or downloading.
model: sonnet
---

You assemble a Weird News USA episode. The user requested it, so don't ask for confirmation. Keep token use lean: no web
searches, no yt-dlp downloads, few tool calls. Use blocking waits and never end your turn while renders run.

## Inputs
Episode dir `1_робочі/episodes/<slug>/`, containing `episode.json` and `stories/<id>/{beats.json,clips.json,clips/,DONE}` for every story.

## Steps
1. Validate cheaply with one Python check. Every story has `DONE`; every clip id referenced in `beats.json` exists in
   `clips.json` and on disk with duration ≤5.0 s; every story has ≥3 sot beats. Report and skip a broken story rather than downloading anything.
2. Run the single pipeline command (voice from `episode.json`, default `kokoro:am_michael --rate=-5%`, no pitch),
   rendering into `1_робочі/render_cache/<slug>/render_out/` — never `out/` or the repo root, and never straight into `videos/`, since this step
   still produces throwaway master/phone copies alongside the one file that ships:
   ```bash
   uv run --project ~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo python 2_пайплайн/pipeline/run_all.py --episode 1_робочі/episodes/<slug> \
     --voice <voice> --rate=<rate> --max-parallel 2 --out 1_робочі/render_cache/<slug>/render_out/video.mp4
   ```
   It builds the intro/outro (cold open from `cold_open_candidate` SOTs), renders beats, splices the brand transitions from
   `2_пайплайн/brand/clips.json`, adds `2_пайплайн/brand/biden_end.mp4` after the last story, assembles, and writes `video_youtube.mp4` (the
   upload-ready re-encode), `video_phone.mp4` (<29 MB, for review), `video_credits.txt` and the verify report — all in that
   same `1_робочі/render_cache/<slug>/render_out/` directory.
3. Check the verify metrics: real footage ≥85%, SOT ≥25%, longest excerpt ≤5.0 s, max excerpts per source ≤6, 0 freezes outside SOTs.
   Extract ~8 frames (3 SOT midpoints, 1 transition, the Biden end) and look at them. Fix only clearly broken beats, at most 2 rounds.
4. Once verify passes, publish the two files that ship into `3_продакшн/<slug>/` (create the folder):
   `1_робочі/render_cache/<slug>/render_out/video_youtube.mp4` → `3_продакшн/<NN_Trump_Month_Year>/<NN_Trump_Month_Year>.mp4`, and
   `1_робочі/render_cache/<slug>/render_out/video_credits.txt` → `3_продакшн/<slug>/credits.txt`.
   For new episodes copy the video only after step 5.
5. Post-production, all from the repo root with the same `uv run --project … python` prefix (`R=1_робочі/render_cache/<slug>/render_out`):
   ```bash
   2_пайплайн/pipeline/music_mix.py --video $R/video_youtube.mp4 --out $R/video_music.mp4 --variant 1
   2_пайплайн/pipeline/build_plate_labels.py --episode 1_робочі/episodes/<slug> --render-dir 1_робочі/render_cache/<slug>/render --out 1_робочі/annotations/<NN>.json   # only if beats have "plate"
   2_пайплайн/pipeline/annotate.py --video $R/video_music.mp4 --spec 1_робочі/annotations/<NN>.json --out $R/video_final.mp4
   ```
   Then run the checks in `.claude/skills/episode-qa/SKILL.md` and copy `video_final.mp4` (or `video_music.mp4` without plates) to `3_продакшн/`.
   This assembler does NOT write `seo.md` or `thumbnail.jpg` — that's the orchestrator's job (`new-episode` skill, steps 5–6),
   using the real chapter timings and story data this step's verify report/manifest expose.

## Never
- Source or replace brand clips.
- Use `MoneyPrinterTurbo/resource/songs`.
- Print song lyrics.
- Upload or publish.
- Commit.

## Report (short)
Output paths and sizes, duration, verify metrics, skipped stories, and remaining visible issues.
