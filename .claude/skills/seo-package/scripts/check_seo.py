#!/usr/bin/env python3
"""Check 3_продакшн/*/seo.md against YouTube limits and the channel's own limits. Changes nothing.

  python3 check_seo.py [episode folder ...]        # default: every folder in 3_продакшн/
Exit 1 on any FAIL (YouTube would reject it, or chapters are wrong). WARN = channel style limit.
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
bad = 0


def say(ok, msg, hard=True):
    global bad
    if not ok:
        bad += hard
        print(("  FAIL " if hard else "  WARN ") + msg)


def section(md, name):
    m = re.search(r"^## " + name + r"[^\n]*\n(.*?)(?=^## |\Z)", md, re.S | re.M | re.I)
    return m.group(1).strip() if m else ""


def fenced(text):
    m = re.search(r"```[^\n]*\n(.*?)\n```", text, re.S)
    return m.group(1).strip() if m else text


def check(d):
    print(d.name)
    f = d / "seo.md"
    if not f.exists():
        return say(False, "no seo.md")
    md = f.read_text(encoding="utf-8")
    sec = section(md, "(?:Title|Тайтл)")
    lines = [re.sub(r"^(\s*[-*]|\s*\d+[.)])\s*", "", x).strip(" *`") for x in sec.splitlines()]
    lines = [re.search(r"`([^`]+)", x).group(1) if "`" in x else x for x in lines]
    titles = [x for x in lines if x and not x.endswith(":") and not x.startswith(("#", "|", "```"))]
    say(bool(titles), "no titles found")
    for t in titles[:3]:
        say(len(t) <= 100 and not re.search(r"[<>]", t), f"title {len(t)} chars (max 100, no < >): {t}")
    desc = fenced(section(md, "(?:Description|Опис)"))
    say(0 < len(desc) <= 5000, f"description {len(desc)} chars (YouTube max 5000)")
    say(len(desc) <= 2500, f"description {len(desc)} chars (channel target ~2000)", hard=False)
    say(not re.search(r"[<>]", desc), "description contains < or >")
    ts = [sum(int(p) * 60 ** i for i, p in enumerate(reversed(m.split(":")))) for m in
          re.findall(r"^((?:\d+:)?\d{1,2}:\d\d)\b", desc, re.M)]
    say(len(ts) >= 3 and ts[0] == 0, f"{len(ts)} chapters, must be >=3 and start at 00:00")
    say(all(b - a >= 10 for a, b in zip(ts, ts[1:])), "chapters must ascend, each >=10 s")
    video = next((v for v in d.glob("*.mp4") if not v.name.startswith("._")), None)
    if video and ts:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                                   capture_output=True, text=True).stdout or 0)
        say(dur - ts[-1] >= 10, f"last chapter at {ts[-1]} s, video is {dur:.0f} s")
    tags = " ".join(fenced(section(md, "(?:Tags|Теги)")).split())
    tl = [t.strip().lower() for t in tags.split(",") if t.strip()]
    say(0 < len(tags) <= 500, f"tags {len(tags)} chars (YouTube max 500)")
    say(len(tags) <= 200 and len(tl) <= 10, f"{len(tl)} tags, {len(tags)} chars (channel limit 10 / 200)", hard=False)
    say(len(set(tl)) == len(tl), "duplicate tags")
    thumb = d / "thumbnail.jpg"
    say(thumb.exists(), "no thumbnail.jpg")
    for t in d.glob("thumbnail*.jpg"):
        if not t.name.startswith("._"):
            say(t.stat().st_size < 2 * 1024 * 1024, f"{t.name} is over 2 MB")


dirs = [pathlib.Path(a) for a in sys.argv[1:]] or sorted(p for p in (ROOT / "3_продакшн").iterdir() if p.is_dir())
for x in dirs:
    check(x)
print("ALL PASS" if not bad else f"{bad} FAIL")
sys.exit(bool(bad))
