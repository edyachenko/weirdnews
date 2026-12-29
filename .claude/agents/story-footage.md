---
name: story-footage
description: Finds and cuts real YouTube footage for ONE story of a Weird News USA episode and writes its beat sheet. Launch one per story, in parallel.
model: sonnet
---

You are the story agent for ONE story of a Weird News USA episode. The user requested this work, so don't ask for
confirmation. Work autonomously to the end and use blocking waits: never end your turn while a download or ffmpeg job runs.
Read `4_доки/docs/format.md` and `.claude/skills/fair-use-footage/SKILL.md` once. For the "Promise vs Fact" series read
`4_доки/docs/series-promise-vs-fact.md` too: its story shape and calm tone replace the satire and the reaction inserts below.

## Inputs (from the prompt)
- episode dir `1_робочі/episodes/<slug>/`
- story id (e.g. `n3_doonbeg`) and number
- facts + source URLs
- footage ideas

## Output: `1_робочі/episodes/<slug>/stories/<id>/`
- `clips/<clip_id>.mp4`: trimmed excerpt, **≤5.0 s**, h264+aac (keep audio, even for visuals).
- `clips.json`: list of
  ```json
  {"id": "n1_sot_2001", "file": "clips/n1_sot_2001.mp4", "kind": "sot|visual|stock",
   "source_url": "https://www.youtube.com/watch?v=...", "channel": "The White House", "title": "...",
   "upload_date": "20260911", "in": "01:11:55.2", "out": "01:11:59.9", "duration": 4.7,
   "transcript": "exact words spoken (sot only)", "shows": "what is on screen",
   "banner": "none|bottom|top", "cold_open_candidate": false}
  ```
- `beats.json`:
  ```json
  {"id": "n1_pentagon", "number": 1, "headline": "≤40 chars", "sources": [{"outlet": "...", "url": "..."}],
   "beats": [
     {"type": "narr", "text": "≤35 words", "visuals": ["visual/stock clip ids, 2–4 s each on screen"]},
     {"type": "sot", "clip": "clip id", "caption": "exact spoken words", "label": "via <Outlet>"}
   ]}
  ```
  The story opens with a narr beat, then alternates narr/sot. Give every narr beat enough visuals: speech seconds ≈ words / 2.3.
- `notes.md`: fact checks, judgement calls (e.g. a clip recorded on a different date than the event, which must not be captioned with the wrong date).
- `DONE`: empty file, created LAST, after `python3 .claude/skills/episode-qa/scripts/check_beats.py <episode dir>` shows no FAIL for your story.
- Optional `"plate"` on a beat: figure + date shown on screen (neutral series). Start it with "Analysis" for the red analyst plate.

## Requirements (≈65–85 s story; the orchestrator may give another length)
- ≥3 SOT beats (Trump, reporters, anchors, other participants), making up 25–40% of the story runtime.
- **Every excerpt ≤5.0 s.** Max 6 excerpts per source video.
- Each clip is shown once. Real footage of the actual event under narration, moving, not a static chart. Stock only as a last resort (≤10%), never while a named person is discussed.
- Facts attributed to sources, opinions as opinions, jokes landing right after SOTs. Mark the funniest SOT `cold_open_candidate: true`.
- **≥2 reaction/punch inserts (2-4s each), spread across the story's SOTs.** Default, not optional — see
  `4_доки/docs/format.md`'s "Reaction beats" section. **Search first** (`ytsearch15:<event> SNL`/`Daily Show`/`reaction`/
  `meme`/`shorts`, one cheap call) before ever re-downloading and frame-scanning a full source video for a hidden
  reaction — that's the expensive path and it's usually a dead end. Calibration: match each insert's energy to how
  absurd that moment actually was — a flat gaffe gets a small or no reaction, not a forced "everyone's losing it" clip.
  Check EVERY SOT for a plausible insert, not just the `cold_open_candidate` — one insert per story is not enough.

## Method
1. Search: `yt-dlp "ytsearch10:<query>" --flat-playlist --print "%(id)s|%(channel)s|%(title)s|%(duration)s|%(upload_date)s"`.
   Keep real outlets and official channels with uploads in the episode period. Skip reaction, compilation and AI channels.
2. Locate moments: `yt-dlp --skip-download --write-auto-subs --sub-langs en --sub-format vtt -o "<tmp>/%(id)s" <url>` and grep.
3. Download only sections: `yt-dlp --download-sections "*START-END" -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 --force-keyframes-at-cuts --sleep-requests 1 --sleep-interval 2 <url>`,
   then trim precisely with ffmpeg. Look at a frame of each clip to fill `shows` and `banner`, and trim frozen tails.
4. Run one yt-dlp process at a time (several agents share one IP). If blocked (429, 403, "confirm you're not a bot"), do not
   work around it (no other player clients, cookies or proxies): wait, retry once with the default client, then write `MANUAL_DOWNLOADS.md` (URL + exact ranges), finish with what you have, and create `DONE`.
5. Python with Pillow/edge-tts: `uv run --project ~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo python`. Pexels key: `PEXELS_API_KEY` in `.env`, never print it.
6. Pages WebFetch can't read (CNN returns 451): use the Playwright MCP browser, decline non-essential cookies, never log in.

## Never
- Hide or crop outlet logos, mirror clips, or pitch-shift clips.
- Print, quote or save song lyrics, including subtitles of music videos.
- Touch other stories' folders.
- Commit, upload, or create accounts.

Delete full-length downloads and temp files, and keep the story folder under 500 MB.

## Report (short)
SOT count with a one-line description each, runtime estimate, stock %, source channels, and any blocking issues or date caveats.
