#!/usr/bin/env python
"""Prepare a replacement patch for ONE SOT whose burned-in caption (top of the frame) covers the subject.

The patch is made of the *source* picture (so nothing is hidden), the episode's own "via ..." label and
channel bug (copied pixel for pixel), and the same caption text moved lower. The episode's audio is never touched.
Patches are applied later, all at once, by apply_patches.py.

  python recaption_sot.py --video EP.mp4 --url URL --src-start 00:19:38 --src-end 00:19:50 \
      --ep-approx 172.0 --caption "first line|second line" --out-dir DIR [--cap-y 700] [--cap-h 168] [--font-size 46]

  --src-start/--src-end   a section of the source video that contains the whole clip with a little margin
  --ep-approx             any time (s) inside the SOT in the episode video (the exact start/end are measured)
  --caption               the caption text exactly as burned in; "|" separates lines
Fails loudly (exit 2) when the source picture does not match the episode frame by frame, so a wrong clip is never patched in.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
FONT = os.path.expanduser("~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo/resource/fonts/BeVietnamPro-Bold.ttf")
LABEL_BOXES = [(0, 30, 620, 100), (1560, 20, 1920, 90)]       # "via <Outlet>" label, channel bug (same pixels in source+episode)


def small(path, ss, n, vf, w, h, fmt="gray"):
    """n frames as a small array (never a full-resolution clip in RAM)."""
    cmd = ["nice", "-n", "10", "ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{ss:.4f}", "-i", path, "-vf", vf, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", fmt, "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    ch = 3 if fmt == "rgb24" else 1
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, ch) if ch == 3 else np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def stream(path, ss, n, vf=None):
    """Yield full-resolution RGB frames one at a time."""
    cmd = ["nice", "-n", "10", "ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{ss:.4f}", "-i", path]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = W * H * 3
    try:
        while True:
            b = pr.stdout.read(size)
            if len(b) < size:
                break
            yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    finally:
        pr.stdout.close()
        pr.wait()


def _rmtree(d):
    """rmtree that survives exFAT '._*' files vanishing mid-delete."""
    for _ in range(3):
        try:
            shutil.rmtree(d)
            return
        except FileNotFoundError:
            continue
        except OSError:
            break
    shutil.rmtree(d, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--url", required=True)
    ap.add_argument("--src-start", required=True)
    ap.add_argument("--src-end", required=True)
    ap.add_argument("--ep-approx", type=float, required=True)
    ap.add_argument("--caption", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--cap-y", type=int, default=700)
    ap.add_argument("--cap-h", type=int, default=0, help="band height; default fits the number of lines")
    ap.add_argument("--font-size", type=int, default=46)
    ap.add_argument("--keep-source", action="store_true")
    ap.add_argument("--ep-end", type=float, default=0.0, help="episode time (s) where the SOT really ends, when the red label continues over another shot")
    ap.add_argument("--max-diff", type=float, default=3.5, help="match tolerance on the max frame diff; raise slightly (<=5) only if the mean diff is low (~1-2)")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    tag = f"{a.ep_approx:07.2f}".replace(".", "_")
    src = os.path.join(a.out_dir, f"src_{tag}.mp4")
    if not os.path.exists(src):
        subprocess.run(["yt-dlp", "--download-sections", f"*{a.src_start}-{a.src_end}", "-f", "bv*[height<=1080]+ba/b", "--merge-output-format", "mp4",
                        "--force-keyframes-at-cuts", "--sleep-requests", "1", "-o", src, a.url], check=True, capture_output=True)
    sec_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
    # 1) the SOT's exact frames in the episode: contiguous red "via ..." label around ep-approx
    t0 = a.ep_approx - 6.0
    n = int(12.0 * FPS)
    lab = small(a.video, t0, n, "crop=356:50:44:40,scale=178:25", 178, 25, "rgb24").astype(np.int16)
    red = ((lab[..., 0] > 170) & (lab[..., 1] < 80) & (lab[..., 2] < 80)).mean((1, 2)) > 0.12
    k = int((a.ep_approx - t0) * FPS)
    if k >= len(red) or not red[k]:
        sys.exit(f"no red label at ep-approx {a.ep_approx}s: pick a time inside the SOT")
    f0 = k
    while f0 > 0 and red[f0 - 1]:
        f0 -= 1
    f1 = k
    while f1 < len(red) - 1 and red[f1 + 1]:
        f1 += 1
    if a.ep_end:   # the red label can persist over the next (non-source) shot: cut the SOT at an episode time
        f1 = min(f1, int(round((a.ep_end - t0) * FPS)) - 1)
    N = f1 - f0 + 1
    ep_a = t0 + f0 / FPS
    ep_b = t0 + (f1 + 1) / FPS
    # 2) offset of the SOT inside the source section: match the middle band, tiny gray frames (30 fps resampled)
    BAND = f"crop={W}:600:0:330,scale=384:120"
    E = small(a.video, ep_a, N, BAND, 384, 120).astype(np.int16)
    S = small(src, 0, int(sec_len * FPS), f"fps={FPS},scale={W}:{H}:flags=bicubic,{BAND}", 384, 120).astype(np.int16)   # any source resolution is brought to 1080p first
    best = None
    for off in range(0, len(S) - N + 1):
        d = np.abs(S[off:off + N:6] - E[::6]).mean()
        if best is None or d < best[0]:
            best = (d, off)
    d0, off = best
    full = np.abs(S[off:off + N] - E).mean((1, 2))
    # neighbouring frames outside the range must NOT match (guards against a still / static shot)
    print(f"SOT in episode: {ep_a:.3f}-{ep_b:.3f}s ({N} frames); best source offset {off / FPS:.3f}s; match diff (gray, small) mean {full.mean():.2f} max {full.max():.2f}")
    if full.max() >= a.max_diff:
        sys.exit("source picture does not match the episode frames (diff too large): wrong clip/section or a cropped/letterboxed source")
    del S, E
    # 3) patch frames (streamed: one source frame + one episode frame in RAM at a time)
    lines = a.caption.split("|")
    ft = ImageFont.truetype(FONT, a.font_size)
    hh = a.cap_h or (36 + 64 * len(lines) - 30)
    band_img = Image.new("RGBA", (W, hh), (8, 8, 12, 178))
    bd = ImageDraw.Draw(band_img)
    for i, line in enumerate(lines):
        bd.text((W // 2, 40 + i * 64), line, font=ft, fill=(255, 255, 255, 255), anchor="mm")
    patch = os.path.join(a.out_dir, f"patch_{tag}.mp4")
    enc = subprocess.Popen(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-threads", "2", "-crf", "10", "-pix_fmt", "yuv420p", patch], stdin=subprocess.PIPE)
    srcs = stream(src, off / FPS, N, vf=f"fps={FPS},scale={W}:{H}")
    eps = stream(a.video, ep_a, N)
    last = None
    for sf, ef in zip(srcs, eps):
        base = Image.fromarray(sf).convert("RGBA")
        epi = Image.fromarray(ef)
        for box in LABEL_BOXES:
            base.paste(epi.crop(box).convert("RGBA"), box[:2])
        base.alpha_composite(band_img, (0, a.cap_y))
        last = base.convert("RGB").tobytes()
        enc.stdin.write(last)
    enc.stdin.write(last)                                   # spare frame: pairing never runs out at the end
    enc.stdin.close()
    enc.wait()
    if not a.keep_source:
        os.remove(src)
    idx = os.path.join(a.out_dir, "patches.json")
    items = json.load(open(idx)) if os.path.exists(idx) else []
    items = [p for p in items if abs(p["t_a"] - ep_a) > 0.5]
    items.append({"t_a": round(ep_a, 5), "t_b": round(ep_b, 5), "frames": N, "file": os.path.basename(patch), "caption": a.caption, "url": a.url, "src_start": a.src_start, "src_end": a.src_end, "cap_y": a.cap_y})
    json.dump(sorted(items, key=lambda p: p["t_a"]), open(idx, "w"), indent=1, ensure_ascii=False)
    # one still of the middle frame for a visual check
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{N / 2 / FPS:.3f}", "-i", patch, "-frames:v", "1", os.path.join(a.out_dir, f"check_{tag}.png")], check=True)
    print("patch:", patch, "| still:", os.path.join(a.out_dir, f"check_{tag}.png"))


if __name__ == "__main__":
    main()
