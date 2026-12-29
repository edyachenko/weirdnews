#!/usr/bin/env python
"""Overlay the patches made by recaption_sot.py onto an episode video (video re-encoded once, audio copied bit for bit).

  python apply_patches.py --video in.mp4 --patches DIR --out out.mp4        # DIR holds patches.json + patch_*.mp4
"""
import argparse
import json
import os
import subprocess

FPS = 30


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--patches", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--crf", type=int, default=16)
    a = ap.parse_args()
    items = json.load(open(os.path.join(a.patches, "patches.json"), encoding="utf-8"))
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.video]
    for p in items:
        cmd += ["-i", os.path.join(a.patches, p["file"])]
    parts, last = [], "0:v"
    for i, p in enumerate(items, 1):
        parts.append(f"[{i}:v]setpts=PTS-STARTPTS+{p['t_a']:.5f}/TB[p{i}]")
        parts.append(f"[{last}][p{i}]overlay=0:0:enable='between(t,{p['t_a']:.5f},{p['t_b'] - 0.001:.5f})':eof_action=pass[v{i}]")
        last = f"v{i}"
    cmd += ["-filter_complex", ";".join(parts), "-map", f"[{last}]", "-map", "0:a", "-c:v", "libx264", "-threads", "3", "-crf", str(a.crf), "-preset", "medium",
            "-pix_fmt", "yuv420p", "-colorspace", "smpte170m", "-color_primaries", "smpte170m", "-color_trc", "bt709", "-color_range", "tv",
            "-c:a", "copy", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print("written", a.out, f"({len(items)} patches)")


if __name__ == "__main__":
    main()
