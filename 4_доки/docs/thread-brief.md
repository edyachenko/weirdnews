# Brief for a video thread (episodes 16-22)

One session makes one episode. An orchestrator session plans and owns `4_доки/STATE.md` and the shared docs.
The owner's goal: 7 Trump videos, each with its own hook and at least 2 knockout moments, things people will comment on.
He delegated story selection to the orchestrator: there is no story-list checkpoint. Talk to him in Ukrainian, short.

## Read first

`CLAUDE.md`, `4_доки/STATE.md`, `4_доки/docs/format.md`, `4_доки/docs/plan-7-videos.md` (your row: stories, reserves, hook),
then the skill `.claude/skills/new-episode/SKILL.md` and, at their steps, `fair-use-footage`, `episode-qa`, `seo-package`, `news-thumbnails`.

## Two phases

**Phase A, preparation (no downloads, no yt-dlp, no render):**
1. Check every quote, date and number of your stories against the source pages (web search and fetch; CNN needs the browser).
   The pools were built from search summaries: nobody opened the pages or watched the videos. Drop or reword what does not hold;
   swap in a reserve when a story falls apart. Keep at least 2 of the 3 knockouts.
2. Write `1_робочі/episodes/<slug>/episode.json` (title, period, 8 stories in countdown order with a one-line brief, voice
   `kokoro:am_michael`, rate `-5%`) and `research.json` for the chosen stories with the checked sources and candidate video URLs.
3. Draft the hook: 3 title options and 3 thumbnail ideas that differ from the other six episodes in the plan.

**Phase B, production (footage, script, render, QA, SEO, thumbnails):** the rest of the `new-episode` skill.

If your prompt says "preparation only", stop after phase A, report, and wait: the orchestrator or the owner will tell you to continue.

## Rules that past episodes broke

- The viewer sees each clip once. At most 6 excerpts from one source video. Every excerpt at most 5.0 s.
  Run `.claude/skills/episode-qa/scripts/check_beats.py` before the render and fix every FAIL.
- Length 8-10 minutes: 8 stories of about 65-85 s. Then `music_mix.py` and plates as in `.claude/agents/episode-assembler.md`.
- Words in quotation marks (script, captions, title, thumbnail) are his exact words from the footage.
- No medical diagnoses. "Appears to doze" at most once per episode, with the White House's answer.
- Thumbnails: 3 variants that test different ideas, real frames only, checked at phone size.

## Sharing one machine with other threads

- Write only inside your episode's folders: `1_робочі/episodes/<slug>/`, `1_робочі/render_cache/<slug>/`, `3_продакшн/<folder>/`.
  Do not edit `STATE.md`, shared docs, pipeline code, other episodes, or the sibling folder `../weirdnews`.
  A pipeline bug: report it to the orchestrator instead of patching shared code, unless the render cannot proceed without a one-line fix.
- **One heavy render at a time.** Before `run_all.py`, `music_mix.py` or `annotate.py` take the lock with
  `mkdir 1_робочі/render_cache/.render_lock` (it fails while another thread renders: wait and retry every minute, by sleeping, not by ending the turn);
  after the render `rmdir` it, also when the render fails.
- **YouTube is touchy on this machine** (it asked "confirm you're not a bot" on 2026-12-29). At most 2 footage agents per thread,
  one yt-dlp process per agent, with the sleeps from `CLAUDE.md`, sections only. Blocked: do not work around it. Wait, retry once,
  write `MANUAL_DOWNLOADS.md` in the episode folder, go on with the stories that work, and report which clips the owner must fetch.
- Disk is tight (about 24 GB free). Delete your render cache once the result is verified and copied to `3_продакшн/`.
- Heavy work goes to Sonnet subagents, as the repo describes.
- Do not commit or push: several threads share this checkout. The orchestrator commits. Do not publish or upload anything.

## Done (phase B)

`3_продакшн/<folder>/<folder>.mp4` passes `verify.py` and the `episode-qa` checklist, with `thumbnail.jpg`, `thumbnail_B.jpg`,
`thumbnail_C.jpg`, `seo.md` (passes `check_seo.py`) and `credits.txt` next to it. Final report in Ukrainian: length, verify numbers,
stories and knockouts that made it, swaps, quotes that could not be confirmed, what was not checked, path to the phone-size copy.
