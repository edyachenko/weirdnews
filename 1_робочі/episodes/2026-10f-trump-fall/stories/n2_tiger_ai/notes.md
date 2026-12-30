# n2_tiger_ai notes (2026-12-30)

## Sources and method
All footage from outlets' own players (direct m3u8/mp4; CBC and Brightcove through yt-dlp with those extractors only).
No YouTube request in this pass, and no yt-dlp run on a page with a YouTube embed (whitehouse.gov and france24 pages were
read with curl only). The first pass, before YouTube closed, made 6 searches and one subtitle attempt.
LBC and 1News `in`/`out` are times in the full video. CBC clips come from the 85 s vertical (480x852) report.
Refused or blocked, left alone: MS NOW, Mediaite, Al Jazeera (403), Yahoo, WFLA (429), ITV (HTTP/2 error), Dailymotion stream (403).

## Screening
Every clip viewed at 0.5 s steps: no frame of the real attack. The CBC source contains it at about 12.5-19 s and a still of it
in the Truth Social screenshot at about 57.5-62.5 s: never recut from those ranges. Victim photos in CBC, 1News and GB News
were left out; GB News was dropped entirely (name and photo on screen).

## Judgement calls
- Burned CBC captions show in n2_sot_park (our caption will duplicate them) and in the CBC visuals; n2_v_sign2 captions read
  "for the coroner to decide what part this played in his death". No name appears on screen in any kept clip.
- CBC video is vertical; check how the render frames it.
- Family's request is told straight; first joke comes after the AI video is introduced.
- n2_sot_shocked: Mary Trump, not Marr (she answers him). The audio may carry a trace of the word before "even"
  (heard as "I think as"); caption starts at "Even though".
- No Trump SOT exists. Trump visuals are neutral rally footage (Oct 9 Syracuse, Oct 25 Port Huron), not tied to the posts.
- No Piers Morgan or Downing Street footage: both lines run over Trump visuals. Morgan quote per 1News; Downing Street per research.
- CBC says the victim was 24, others 23; no age is used.
- SOTs are 1 CBC reporter, 1 1News anchor, 4 LBC (Marr 1, Mary Trump 3); no satire insert (see MANUAL_DOWNLOADS.md).
- AI clip: audio of n2_v_ai is CBC's voice-over track, not to be played (visual only).
- Thumbnail: n2_spare_2 at 2.0 s (real frame, never the AI video).

## Orchestrator review, fixes for the second pass (2026-12-30)
Screened first/middle/last frames: no attack footage. To fix:
1. n2_v_ph1 and n2_v_ph3 open on another shot (reporter / speaker): trim the head.
2. n2_v_sign opens on an AI frame with "before he died": recut. n2_v_sign2 carries captions about the motive and the coroner: drop it.
   Replace both with clean park shots (1News: drone over the gate, road sign at dusk; or another outlet's horizontal video).
3. n2_v_sy1..sy6 look like one shot shown six times: keep at most two; add three or four different October scenes with Trump
   (boarding or leaving a plane, Oval Office, walking to Marine One, a phone in his hand if real), other outlets and dates.
4. More of the AI clip in a horizontal or larger version, muted, no lyrics on screen, at most two excerpts.
5. Cold-open candidate: none for this story. The death is not a teaser.
6. Drop "Downing Street would not comment on his posts" unless there is a picture for it.

## Second pass (2026-12-30): all six fixes applied
1. n2_v_ph1 and n2_v_ph3: leaked head frames trimmed.
2. CBC sign, sign2 and tiger replaced by 1News Oct 12 park footage (n2_v_enclosure, n2_v_gate; horizontal, countdown badge).
3. Syracuse cut to one shot (n2_v_sy1). Added Oct 16 South Lawn (FOX 5 DC: n2_v_gag, gag2, mo1 walk, mo2 boarding Marine One)
   and Oct 9 walk with Mike Tyson (LiveNOW from FOX: n2_v_ty, has a lower-third ticker). No plane scene or phone found/used.
4. AI clip recut at 1080x1920 from CBC (3.9 s, one excerpt, MUTE). No horizontal copy found; a second excerpt is not possible:
   the only other tiger shot carries a burned caption with the victim's name.
5. No cold-open candidate.
6. Downing Street line removed.
Captions of n2_sot_shocked and n2_sot_disregard are exact shortened parts, starting "..."; `banner` removed from all clips.
Replaced files are in clips/replaced/ and are no longer listed in clips.json.
NBC's Oct 11 park report was fetched and rejected: it contains the attack footage. Nothing from it is in the story.
The YouTube section and the source lists above still apply; the older "Screening" bullets about CBC visuals are superseded.
