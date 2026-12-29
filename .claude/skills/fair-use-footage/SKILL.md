---
name: fair-use-footage
description: Rules and method for finding, cutting and logging real news footage for Weird News USA. Use when sourcing clips, replacing a clip, answering "чи можна брати цей кадр", handling a Content ID claim, or when a yt-dlp download is blocked. Triggers - «знайди кадри», «відеоряд», «fair use», «правила кліпів», «прилетів claim», «ютуб блокує завантаження».
---

# Fair-use footage

The channel comments on public events with short excerpts of real footage. These rules are fixed by the owner.
Follow them, do not debate them. Contract for one story: `.claude/agents/story-footage.md`. Look of an episode: `4_доки/docs/format.md`.

## Hard limits

| Rule | Value |
|---|---|
| Longest excerpt | ≤5.0 s, any source, original audio or muted |
| Excerpts from one source video | ≤6 per episode, muted visuals included (`verify.py` counts only SOTs, `check_beats.py` counts all) |
| Two excerpts in a row from one source | avoid; put the host or another source between them |
| Real footage | target 100%, floor 85% |
| Original audio (SOT) | ≥25% of the episode |
| Same excerpt shown twice | no (see `episode-qa`); the cold open is the one exception |

## What makes an excerpt belong here

1. **It is commented on.** The host sets it up, or answers it, in the beat next to it. No clip is there only to look nice.
2. **It shows what the voice names.** The event itself, not a random person at a microphone.
3. **It is only as long as the point needs.** Often 2–4 s is enough.
4. **It stays intact.** Never crop out or blur an outlet's logo in the video, never mirror, pitch-shift or speed-shift to dodge matching.
5. **It is honest.** No cut that changes the meaning of the words. A clip from another date is never captioned with the event's date.
6. **It is logged.** `clips.json` holds URL, channel, title, upload date, in/out and transcript. A claimed clip can then be swapped in minutes.

## Where to look, in order

1. Public-domain or official: White House, C-SPAN pool feeds, agencies, Congress. Check each item: an official channel can carry third-party material.
2. News outlets' own uploads: AP, Reuters, CBS, NBC, ABC, PBS, Fox, CNN, Forbes Breaking News, local TV.
3. The person's own channel.
4. A named satire show's own upload, only for a reaction beat.
5. Pexels: last resort, ≤10%, never while a named person is discussed.

Skip reaction, compilation, re-upload and AI channels, song and music-video footage, sports broadcasts (blocked worldwide by the rights holders), and studio documentaries.

## Method

1. Search with `yt-dlp "ytsearch10:<query>" --flat-playlist --print "%(id)s|%(channel)s|%(title)s|%(duration)s|%(upload_date)s"`.
2. Find the moment in the auto-subtitles, not by watching: `--skip-download --write-auto-subs --sub-langs en`.
3. Download only the section (`--download-sections "*START-END" --force-keyframes-at-cuts`), then trim with ffmpeg.
4. No subtitles, or a disputed word: transcribe the section locally (needs the setup venv):
   ```bash
   uv run --project ~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo python .claude/skills/fair-use-footage/scripts/transcribe.py clip.mp4 words.json --model small.en
   ```
5. Pick by eye. Titles lie. `contact_sheet.py` gives a labelled sheet:
   ```bash
   python3 .claude/skills/fair-use-footage/scripts/contact_sheet.py folder <clips_dir> sheet.jpg
   python3 .claude/skills/fair-use-footage/scripts/contact_sheet.py video <section.mp4> sheet.jpg --step 3
   ```
6. Look at the first and last frame of every excerpt: black frames, wipes and pop-ups hide there.

## When YouTube blocks a download

"Sign in to confirm you're not a bot", 429 or 403: **stop, do not work around it.** No other player clients, cookies or proxies.
Wait 30–60 min and retry once with the default client. Keep one yt-dlp process per agent and at most 3 agents, `--sleep-requests 1 --sleep-interval 2`.
Still blocked: write `MANUAL_DOWNLOADS.md` (URL + exact ranges) for the owner, or use another outlet's upload of the same event.

## When a Content ID claim arrives

1. Read it in Studio: which seconds, whose claim, what effect (monetize, block, mute). Report it to the owner; do not dispute or accept it yourself.
2. Find the segment by time in `credits.txt` and the episode's `clips.json`.
3. Offer two options: replace the excerpt with another outlet's footage of the same event and re-render, or leave it. The owner decides, including on any dispute.
4. Add the source to the list below if it claims often.

**Sources that claimed us:** none recorded yet.
