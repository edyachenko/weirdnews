#!/usr/bin/env python
"""Turn the "plate" fields of an episode's beats.json narr beats into an annotate.py spec (yellow figure labels,
red "analysis" labels), timed from the render manifest (exact per-beat durations).

  python build_plate_labels.py --episode 1_робочі/episodes/<slug> --render-dir 1_робочі/render_cache/<slug>/render --out 1_робочі/annotations/<n>.json
"""
import argparse
import json
import os
import subprocess
import textwrap


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=duration", "-select_streams", "v:0", "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--render-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    manifest = json.load(open(os.path.join(a.render_dir, "manifest.json")))
    rows, t = [], 0.0
    for it in manifest:
        d = dur(it["out"])
        rows.append((os.path.basename(it["out"]), it["kind"], t, d))
        t += d
    items = []
    sdir = os.path.join(a.episode, "stories")
    for sid in sorted(os.listdir(sdir)):
        bp = os.path.join(sdir, sid, "beats.json")
        if not os.path.exists(bp):
            continue
        narr = [x for x in json.load(open(bp))["beats"] if x["type"] == "narr"]
        files = [r for r in rows if sid in r[0] and r[1] == "narr"]
        for r, n in zip(files, narr):
            pl = (n.get("plate") or "").strip()
            _, _, t0, d = r
            show = min(4.8, d - 0.9)
            if not pl or show < 2.0:
                continue
            parts = []
            for seg in pl.split(" | "):
                parts += textwrap.wrap(seg, 34) or [seg]
            analysis = pl.lower().startswith(("analyst", "analysis"))
            items.append({"t0": round(t0 + 0.5, 2), "t1": round(t0 + 0.5 + show, 2), "type": "label", "text": "\n".join(parts[:4]),
                          "pos": [60, 170], "anchor": "tl", "style": "red" if analysis else "yellow", "size": 46})
    items.sort(key=lambda x: x["t0"])
    json.dump({"items": items}, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(len(items), "labels; total", round(t, 1), "s")


if __name__ == "__main__":
    main()
