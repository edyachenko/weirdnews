---
name: youtube-channel-analytics
description: >-
  Use when the owner wants a real analytics read of one of their YouTube channels from
  YouTube Studio — why views/impressions dropped, what a stream or the last N published
  videos actually did, what to change and what not to touch — and when a previous
  analytics answer was called shallow or "I could have seen that myself".
  Triggers (UA/EN): «проаналізуй канал», «аналітика каналу», «аналітика трансляції»,
  «розбери останні 10 відео», «чому впали перегляди», «що каже ютуб студія»,
  «прожени цей канал так само», "analyze my channel", "YouTube Studio analytics",
  "why did impressions drop", "analyze last 10 videos".
---

# YouTube channel analytics (Studio, Playwright)

## Overview

A Studio screenshot already shows views, CTR and watch time. Repeating those numbers is
worthless — the owner can read them. **The value is decomposition: split every change
into its source (traffic source × period × video × country) until one cause is left,
put a number on it, and say what is NOT proven.**

Output always lands in files (snapshots + one living `TRACKER.md`), so the next run
compares against a baseline instead of starting over.

## When to use / not

- Use: a channel the owner manages in Studio; a stream; "last N published videos"; a
  drop or spike; a periodic re-check of the tracker.
- Not for: someone else's channel (public data only); keyword volume and SEO packs
  (→ `seo-package`).

## Hard rules

1. **Read-only.** Never change titles, thumbnails, settings, schedules, playlists.
   Changes only after the owner's explicit "yes" for that exact change.
2. **The owner logs in.** Never type passwords or codes. Ask them to sign in in the
   Playwright browser, then continue.
3. **Published only.** "Last N videos" = public, already released. Skip scheduled,
   private, drafts. Say how many you skipped.
4. **Studio lags ~2 days.** State the date the data runs to.
5. **No causal claim without a split.** "Correlates" ≠ "causes". Every conclusion is
   tagged: `факт` / `кореляція` / `гіпотеза`.
6. **Report in the owner's language and style** (in this repo: Ukrainian, short).

## Procedure

Studio URLs, the scraping snippet and known UI traps: `studio-reference.md`.
File templates: `templates.md`.

1. **Setup.** Find the channel ID and the channel's project folder. Output folder:
   `4_доки/research/analytics/`. If `TRACKER.md` exists, read it first —
   its baseline and open hypotheses define what to re-check.
2. **Channel frame (28 days, Advanced mode, dimension = Video).** Hours, views, revenue,
   subs per video. Find what share of watch time is streams vs videos vs Shorts.
3. **Pick the scope** the owner asked for (one video/stream, or last N published).
4. **Per item, pull these splits** (lifetime + 28 d + 7 d):
   - traffic source × {impressions, CTR, views, avg view duration, watch time};
   - drill into the top source (`YT_RELATED` → which neighbour videos feed it;
     `SUBSCRIBER`/`BROWSE` → home vs subs);
   - country × {watch time, revenue} → revenue per 1,000 hours by country;
   - day × {impressions, CTR, views} → find the break date, then compare
     before/after on every source.
5. **History baseline.** Same metrics for the channel's best period (top videos by
   views) — impressions per video, CTR, avg duration. Is the problem *reach*
   (impressions) or *packaging* (CTR) or *holding* (avg duration)? Decide with numbers.
6. **Audience + Research tabs.** Audience: new / casual / regular viewers %, age, sex,
   devices, "channels your audience watches". Research («Дослідження»): which niche
   YouTube puts the channel in (breakout + recent videos in "my niche"). A niche that
   does not match the content is a finding by itself.
7. **Timeline check.** List upload dates; find gaps > 3 days; check title/thumbnail
   format changes by date (the channel's own SEO packs / git log). Line them up with
   the break dates.
8. **Write files** (templates.md): a dated snapshot per scope with raw tables, then
   update `TRACKER.md` — new findings F*, hypotheses H* with expected effect and the
   metric + baseline to check, snapshot row. Never delete old findings; mark them
   superseded.
9. **Answer the owner**: short summary first (5–7 lines), then: what is good, what is
   bad, what to change (each = one hypothesis with metric and recheck date), what NOT
   to touch, what is not established. Offer one next step as a question.

## Depth checklist — before you answer

- [ ] Every "dropped/rose" is split by traffic source and has a date.
- [ ] Reach vs packaging vs holding decided with a number, not a feeling.
- [ ] At least one estimate in money or hours ("fixing X ≈ +N h/month").
- [ ] Revenue per 1,000 h by country (views ≠ money).
- [ ] Compared with the channel's own best period, not only with last week.
- [ ] Each recommendation is testable: one change, one metric, baseline, recheck date.
- [ ] A "not established" section exists.
- [ ] Any advice that contradicts an earlier research doc says so openly.

## Red flags — stop and go deeper

| You are about to write… | Do instead |
|---|---|
| "CTR is X%, views are Y" | split by source; which source moved? |
| "Improve thumbnails / titles" | first prove CTR is the problem (vs impressions) |
| "Audience is from the US" | watch time AND revenue per country |
| "Post more consistently" | show the gap dates next to the break dates |
| a framing/keyword idea for titles | check whether an existing video/stream with that framing already failed |
| "the stream is doing well" | per-source avg duration; where do the hours come from? |

## Common mistakes

- Reading the default Overview only. The answers are in Advanced mode tables.
- Trusting the period chip in the URL — it is sticky; click the chip.
- Mixing scheduled videos into "last N".
- Recommending a change to the channel's main earner without a test plan.
- Leaving findings in chat only. No file = next run starts from zero.
