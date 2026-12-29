"""Find out, from a finished episode video alone, which stretches carry the host's voice-over
(music may play) and which carry original/brand audio (music must stay out).

Needed because a re-render is not always possible (the episode's working data may live on
another machine). Detection, at FPS frames/s on tiny downscaled frames:

  SOT      red "via <Outlet>" label in the top-left corner
  BUMPER   frame matches one of the user's brand dance clips (brand/ymca_*.mp4) -- the transitions
  BIDEN    frame matches brand/biden_end.mp4
  TITLE    near-black title plate
  NARR     everything else (TTS voice over muted footage, intro and outro narration included)
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from common import PIPELINE_GROUP  # noqa: E402

FPS = 10
W, H = 64, 36
BRAND = os.path.join(PIPELINE_GROUP, "brand")


def _frames(path, fps, w=W, h=H):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w, 3).astype(np.float32)


def _label_red(path, fps):
    """Red fraction of the top-left label zone, decoded from a full-resolution crop (the label is ~1% of the frame)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},crop=480:64:0:0,scale=96:13", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    z = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 13, 96, 3).astype(np.int16)
    return ((z[..., 0] > 170) & (z[..., 1] < 80) & (z[..., 2] < 80)).mean(axis=(1, 2))


def _core(f):
    """Centre of the frame only: captions (bottom), labels (top-left) and the bug (top-right) are excluded."""
    return f[:, 4:25, 8:56, :].reshape(len(f), -1)


def _brand_bank(names, fps=5):
    banks = []
    for n in names:
        p = os.path.join(BRAND, n)
        if os.path.exists(p):
            banks.append(_core(_frames(p, fps)))
    return np.concatenate(banks) if banks else np.zeros((0, 21 * 48 * 3), np.float32)


def _min_dist(core, bank):
    out = np.empty(len(core), np.float32)
    for i in range(0, len(core), 64):
        c = core[i:i + 64]
        d = np.abs(c[:, None, :] - bank[None, :, :]).mean(-1)
        out[i:i + 64] = d.min(1)
    return out


def _runs(mask, min_len, gap):
    """Boolean mask -> [(start, end)] frame ranges; closes gaps <= gap, drops runs < min_len."""
    idx = np.flatnonzero(mask)
    runs = []
    for i in idx:
        if runs and i - runs[-1][1] <= gap + 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    return [(a, b + 1) for a, b in runs if b + 1 - a >= min_len]


def detect(video, bumper_thr=None, verbose=False):
    F = _frames(video, FPS)
    n = len(F)
    dur = n / FPS
    # SOT: red label strip, top-left
    red = _label_red(video, FPS)[:n]
    red = np.pad(red, (0, n - len(red)))
    sot = np.zeros(n, bool)
    for a, b in _runs(red > 0.08, int(0.8 * FPS), int(0.5 * FPS)):
        sot[a:b] = True
    # brand clips
    core = _core(F)
    d_ymca = _min_dist(core, _brand_bank(["ymca_1.mp4", "ymca_2.mp4", "ymca_3.mp4", "ymca_4.mp4"]))
    d_biden = _min_dist(core, _brand_bank(["biden_end.mp4"]))
    thr = bumper_thr or 14.0
    bump = np.zeros(n, bool)
    for a, b in _runs((d_ymca < thr) & ~sot, int(0.7 * FPS), int(0.3 * FPS)):
        bump[a:b] = True
    m = int(0.4 * FPS)
    grown = bump.copy()
    for a, b in _runs(bump, 1, 0):
        grown[max(0, a - m):min(n, b + m)] = True
    bump = grown & ~sot
    biden = np.zeros(n, bool)
    for a, b in _runs((d_biden < thr) & ~sot & ~bump, int(1.5 * FPS), int(0.5 * FPS)):
        biden[a:b] = True
    # title plate: near-black frame
    dark_frac = (F.max(axis=3) < 28).mean(axis=(1, 2))          # fraction of near-black pixels
    title = np.zeros(n, bool)
    for a, b in _runs((dark_frac > 0.8) & ~sot & ~bump, int(0.8 * FPS), int(0.2 * FPS)):
        title[a:b] = True
    biden &= ~title
    kind = np.full(n, "NARR", dtype=object)
    kind[sot] = "SOT"
    kind[bump] = "BUMPER"
    kind[biden] = "BIDEN"
    kind[title] = "TITLE"
    if verbose:
        print("d_ymca percentiles", np.percentile(d_ymca, [1, 5, 25, 50]).round(1), "d_biden", np.percentile(d_biden, [1, 5, 25, 50]).round(1))
    return kind, dur


def segments(kind):
    segs, start = [], 0
    for i in range(1, len(kind) + 1):
        if i == len(kind) or kind[i] != kind[start]:
            segs.append((start / FPS, i / FPS, kind[start]))
            start = i
    return segs


if __name__ == "__main__":
    k, dur = detect(sys.argv[1], verbose=True)
    for s, e, kd in segments(k):
        print(f"{s:7.1f} - {e:7.1f}  {e - s:5.1f}s  {kd}")
