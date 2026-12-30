#!/usr/bin/env python3
"""Pre-render check of an episode's beat sheets. Reads JSON only, changes nothing.

  python3 check_beats.py 1_робочі/episodes/<slug> [--no-files]     # --no-files: clips are not downloaded here

FAIL (exit 1): excerpt over 5.0 s, unknown clip id, missing file, story without 3 SOTs.
WARN: clip shown twice, narration longer than its footage, >35 words, >6 excerpts from one source,
      caption over 126 chars, caption placed at the top.
"""
import collections
import json
import os
import sys

WPS = 2.3          # speech rate used by the story agents: seconds = words / 2.3
MAX_S, MAX_WORDS, MAX_SRC = 5.0, 35, 6
MAX_CAP = 126     # 3 lines x 42 chars at full size; longer captions shrink, never get cut


def load(p):
    return json.load(open(p, encoding="utf-8"))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    ep_dir, files = args[0], "--no-files" not in sys.argv
    ep = load(os.path.join(ep_dir, "episode.json"))
    fails, warns, total, sources = [], [], 0.0, collections.Counter()
    for sid in ep["story_order"]:
        d = os.path.join(ep_dir, "stories", sid)
        try:
            beats = load(os.path.join(d, "beats.json"))["beats"]
            raw = load(os.path.join(d, "clips.json"))
        except (OSError, KeyError, ValueError) as e:
            fails.append(f"{sid}: cannot read beats/clips ({e})")
            continue
        clips = {c["id"]: c for c in (raw if isinstance(raw, list) else raw.get("clips", []))}
        used, secs, sots = collections.Counter(), 0.0, 0
        for n, b in enumerate(beats, 1):
            ids = [b["clip"]] if b["type"] == "sot" else b.get("visuals", [])
            have = 0.0
            for i in ids:
                used[i] += 1
                c = clips.get(i)
                if c is None:
                    fails.append(f"{sid} beat {n}: clip '{i}' is not in clips.json")
                    continue
                have += float(c.get("duration") or 0)
                if files and not os.path.exists(os.path.join(d, c["file"])):
                    fails.append(f"{sid} beat {n}: file missing {c['file']}")
            if b["type"] == "sot":
                sots += 1
                secs += have
                cap = b.get("caption") or ""
                if len(cap) > MAX_CAP:
                    warns.append(f"{sid} beat {n}: caption is {len(cap)} chars, it will be set "
                                 f"in smaller type (over {MAX_CAP}); consider trimming")
                if b.get("caption_pos") in ("top", "auto"):
                    warns.append(f"{sid} beat {n}: caption at the top can cover a face, look at the frame")
            else:
                words = len(b["text"].split())
                need = words / WPS
                secs += need
                if words > MAX_WORDS:
                    warns.append(f"{sid} beat {n}: {words} words (max {MAX_WORDS})")
                if have < need:
                    warns.append(f"{sid} beat {n}: speech ~{need:.1f} s, footage {have:.1f} s")
        for i, k in used.items():
            c = clips.get(i)
            if k > 1:
                warns.append(f"{sid}: clip '{i}' shown {k} times")
            if c:
                sources[c.get("source_url", "?")] += 1
                if float(c.get("duration") or 0) > MAX_S + 0.05:
                    fails.append(f"{sid}: '{i}' is {c['duration']} s (max {MAX_S})")
        if sots < 3:
            fails.append(f"{sid}: only {sots} SOT beats (min 3)")
        total += secs
        print(f"{sid}: ~{secs:.0f} s, {sots} SOT, {len(used)} clips")
    for u, k in sources.items():
        if k > MAX_SRC:
            warns.append(f"{k} excerpts from {u}")
    print(f"stories total ~{total / 60:.1f} min (plus cold open, intro, transitions, outro)")
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    print(f"{len(fails)} FAIL, {len(warns)} WARN")
    sys.exit(bool(fails))


if __name__ == "__main__":
    main()
