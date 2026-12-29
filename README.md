# weirdnews: Weird News USA

Automated English news-commentary YouTube episodes built from **real footage**: short
(≤5.0 s) excerpts of news and official videos, a sarcastic TTS host, and the channel's own
brand transitions. Each episode covers one month of Trump's 2nd term, countdown style.

Repo layout is 4 top-level groups — see `CLAUDE.md`'s Layout section for the full map:
`3_продакшн/` (finished, ready to upload), `1_робочі/` (per-episode working data + render
cache), `2_пайплайн/` (render code + brand assets), `4_доки/` (rules, docs, channel identity).

## Setup (fresh clone on a new machine/account)

```bash
git clone git@github.com:edyachenko/weirdnews.git && cd weirdnews
2_пайплайн/scripts/setup.sh     # ffmpeg/yt-dlp/uv, MoneyPrinterTurbo venv, Kokoro voice, .env
2_пайплайн/scripts/doctor.sh    # checks everything and speaks one test line
```

`.env` keys are optional (`PEXELS_API_KEY` for stock, `GEMINI_API_KEY` for month research). Never commit `.env`.
macOS only: Homebrew, Impact font, and Xcode command line tools (`xcode-select --install`) for thumbnails.
Then open Claude Code in the repo and write: *"Прочитай 4_доки/STATE.md і продовжуй"*. MoneyPrinterTurbo is cloned to `~/pet-projects/weirdnews-mpt/` (override with
`WEIRDNEWS_MPT_DIR`); it's used only for its Python venv and fonts.

**What a clone does not contain** (all git-ignored, so copy them over separately if you want them):

- `3_продакшн/*/*.mp4` — the finished renders (100–370 MB each). Everything else for each episode
  (`thumbnail.jpg`, `seo.md`, `credits.txt`) is in git.
- `1_робочі/episodes/*/stories/*/clips/` — downloaded footage. Reproducible from each story's `clips.json`
  (source URL + in/out timestamps), but a re-render needs them back on disk.
- `2_пайплайн/brand/rendered/` — the brand bumpers. Rebuilt automatically by `run_all.py` on first render
  (note: that re-rolls the random transition order).

## Render an episode

```bash
uv run --project ~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo python 2_пайплайн/pipeline/run_all.py \
  --episode 1_робочі/episodes/<slug> --voice kokoro:am_michael --rate=-5% --max-parallel 2 \
  --out 1_робочі/render_cache/<slug>/render_out/video.mp4
```

TTS is cached (`1_робочі/render_cache/tts_cache/`), so re-running with a different
voice/rate/pitch only re-renders the narration, never footage. Everything episode-specific
(story order, title/period, voice defaults, intro/outro text + visuals) lives in the
episode's `episode.json` — see `1_робочі/episodes/2026-09-trump-month/`.

The command produces `video_youtube.mp4` next to `video.mp4`. Then come music and on-screen plates
(`music_mix.py`, `build_plate_labels.py`, `annotate.py`; commands in `.claude/agents/episode-assembler.md`). The result goes to
`3_продакшн/<folder>/<folder>.mp4` with `thumbnail*.jpg`, `seo.md` and `credits.txt`. Only that folder matters for uploading.

## Making a new episode

Read `CLAUDE.md` and `4_доки/docs/format.md` first (the rules everything rests on), then run
the `new-episode` skill (`.claude/skills/new-episode/SKILL.md`): research → story selection →
parallel footage agents (`.claude/agents/story-footage.md`) → assembly
(`.claude/agents/episode-assembler.md`) → review → SEO + thumbnail → the user's explicit
approval before anything is published.
