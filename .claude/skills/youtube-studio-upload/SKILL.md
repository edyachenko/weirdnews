---
name: youtube-studio-upload
description: Fills a YouTube Studio draft for Weird News USA from the episode folder (title, description, tags, three thumbnails, playlist, end screen) and schedules it after the owner's explicit yes. Use for «залий відео», «заповни Studio», «заскедуль», «постав на розклад».
---

# YouTube Studio upload

Source: `3_продакшн/<folder>/` (video, `seo.md`, `thumbnail*.jpg`). Browser: Playwright MCP or the built-in browser.

## Hard rules

1. **Nothing is published or scheduled without the owner's explicit yes for this video, with date and time.** Filling a private draft is a separate, smaller yes.
2. The owner signs in. Never type passwords or codes, never pass a CAPTCHA.
3. Read the channel name in Studio first. `studio.youtube.com` opens the last used channel, which may be another one.
4. Before uploading, run `check_seo.py` and show the owner the `Notes` section of `seo.md`.
5. Do not touch other videos.

## Steps

1. Upload as **private**. If the browser tool cannot take the file size, the owner drags the file in.
2. Title and description: they are contenteditable. Select all, delete, insert the text in one go; typing long text letter by letter can hang the tab.
3. Thumbnail and titles: Test & Compare with 3 titles and 3 images, if the channel has it. Otherwise `thumbnail.jpg`.
4. Playlist from `4_доки/channel/branding.md`. Audience: not made for kids. Language: English. Category: News & Politics.
5. Tags: paste with a comma after each.
6. **Altered or synthetic content:** answer truthfully by Studio's own wording. Facts to use: the footage is real and unaltered, the narrator is a synthetic voice that imitates no real person. If the wording is unclear, ask the owner.
7. **Monetization / ad suitability**, if shown: answer each item by what is in the video (strong language, violence, sensitive events). Never tick "none of the above" by default on a political episode. Show the owner your answers first.
8. End screen: import from the last video or add one video + subscribe. Wait for processing first; "last 20 seconds" errors usually disappear after about a minute.
9. Wait for the copyright check. Any claim: stop, report, follow `fair-use-footage`.
10. After the yes: visibility → schedule → date, time zone, time picked from the list (a typed time may reset). Read all three back.
11. Confirm that the row says Scheduled. After release: check that the A/B test started, pin the comment from `seo.md`.
12. Update the status table in `4_доки/STATE.md`.

## Traps

- UI may be Ukrainian or English; match both.
- Escape can close the whole editor. Use the visible buttons.
- The date must be chosen in the date picker with a real click and a real Return.
- The VidIQ extension can block the schedule panel; ask the owner to turn it off.
- Shorts cannot link a related video until that video is public.
