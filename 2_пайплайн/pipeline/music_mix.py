#!/usr/bin/env python
"""Lay the channel's music bed under a finished episode video.

Music plays ONLY where the host's voice-over is (and on the title plate and the outro). It stays out of
every SOT (the original audio is the joke), the YMCA transitions and the Biden end, which keep their own
audio untouched. Under the voice the music is ducked (sidechain from the narration itself, which is the
only audio in a narration beat).

Which stretch gets which track (the switch always happens inside a YMCA transition, so it is never heard):
  title plate + host intro   theme (its opening hit lands on the title plate)
  #6, #5                     Bed A "Sly Walk"
  #4, #3                     Bed B "Gathering Storm"
  #2, #1                     theme body (the energetic part)
  outro                      outro track, aligned so its final chord lands on the last frame

Segments come from segments.py (works from the finished video alone, so it also covers episodes whose
working data lives on another machine). The video stream is copied untouched.

  uv run --project ~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo python 2_пайплайн/pipeline/music_mix.py \
      --video in.mp4 --out out.mp4 [--variant 1|2]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from common import PIPELINE_GROUP  # noqa: E402
import segments as seg  # noqa: E402

SR = 48000
MUSIC_DIR = os.path.join(PIPELINE_GROUP, "brand", "music")


def read_audio(path, start=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", path]
    if dur:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-9))


def rms_db(a):
    return float(db(np.sqrt((a.astype(np.float64) ** 2).mean() + 1e-12)))


def bed(track, offset_s, length_s, fade_in=0.4, fade_out=0.5):
    """`length_s` of `track` from `offset_s` (looped with a crossfade if the track is too short)."""
    n = int(round(length_s * SR))
    o = int(offset_s * SR)
    out = np.zeros((n, 2), np.float32)
    pos, src = 0, o
    while pos < n:
        if src >= len(track):
            src = 0
        take = min(n - pos, len(track) - src)
        out[pos:pos + take] = track[src:src + take]
        pos += take
        src += take
    fi, fo = min(int(fade_in * SR), n), min(int(fade_out * SR), n)
    if fi:
        out[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    if fo:
        out[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
    return out


def smooth_env(x, rate, attack_s, release_s):
    a = np.exp(-1 / (attack_s * rate))
    r = np.exp(-1 / (release_s * rate))
    y = np.empty_like(x)
    cur = 0.0
    for i, v in enumerate(x):
        k = a if v > cur else r
        cur = k * cur + (1 - k) * v
        y[i] = cur
    return y


def run(video, out_path, variant=1, pause_rel=-11.0, speech_rel=-19.0, title_rel=-8.0, verbose=True, stem=None):
    cfg = json.load(open(os.path.join(MUSIC_DIR, "music.json"), encoding="utf-8"))
    tr = lambda role: read_audio(os.path.join(MUSIC_DIR, cfg[role][variant - 1]))   # noqa: E731
    kind, dur = seg.detect(video)
    segs = seg.segments(kind)
    if verbose:
        print("segments:", len(segs), "duration", round(dur, 1))
    bump = [(s, e) for s, e, k in segs if k == "BUMPER"]
    biden = [(s, e) for s, e, k in segs if k == "BIDEN"]
    title = [(s, e) for s, e, k in segs if k == "TITLE"]
    if len(bump) < 4 or not title:
        raise SystemExit(f"unexpected structure: {len(bump)} bumpers (want one per story + one before Biden), {len(title)} title plates (want 1)")
    orig = read_audio(video)
    n = len(orig)
    total = n / SR
    # ---- voice reference level: RMS of the active frames inside narration segments
    mono = orig.mean(1)
    hop = SR // 100
    nf = len(mono) // hop
    v_db = db(np.sqrt((mono[:nf * hop].reshape(nf, hop).astype(np.float64) ** 2).mean(1)))
    t_f = np.arange(nf) / 100
    k_f = np.array([kind[min(int(t * seg.FPS), len(kind) - 1)] for t in t_f], dtype=object)
    narr = k_f == "NARR"
    ref = np.percentile(v_db[narr], 90)
    active = narr & (v_db > ref - 14)
    V = float(db(np.sqrt((10 ** (v_db[active] / 10)).mean())))
    if verbose:
        print(f"voice reference (active narration frames): {V:.1f} dBFS rms")
    # ---- duck envelope from the narration itself
    s_raw = np.clip((v_db - (V - 22)) / 8.0, 0, 1)
    s_raw[~narr] = 0
    s_env = smooth_env(s_raw, 100, 0.03, 0.45)
    # ---- music timeline
    t_title = title[0][0]
    n_st = len(bump) - 1                       # stories: one bumper before each + one before the Biden end
    k1, k2 = round(n_st / 3), round(2 * n_st / 3)   # thirds of the stories -> Bed A / Bed B / theme body (6 stories: 2+2+2)
    b0, bk1, bk2, b6 = bump[0], bump[k1], bump[k2], bump[-1]
    outro_start = biden[-1][1] if biden else b6[1]
    regions = [
        ("theme", cfg["theme"], t_title, b0[0], 0.0, "hit"),
        ("A", cfg["bed_a"], b0[1], bk1[0], 0.0, "bed"),
        ("B", cfg["bed_b"], bk1[1], bk2[0], 0.0, "bed"),
        ("C", cfg["theme"], bk2[1], b6[0], 14.0, "bed"),
        ("outro", cfg["outro"], outro_start, total, None, "outro"),
    ]
    music = np.zeros((n, 2), np.float32)
    gain_db = np.full(n, -120.0, np.float32)
    s_at = lambda i: s_env[min(i // hop, nf - 1)]   # noqa: E731
    for name, files, t0, t1, off, mode in regions:
        track = read_audio(os.path.join(MUSIC_DIR, files[variant - 1]))
        i0, i1 = int(t0 * SR), min(int(t1 * SR), n)
        L = (i1 - i0) / SR
        if mode == "outro":
            offset = max(0.0, len(track) / SR - L - 0.3)          # last chord lands at the end of the video
            piece = bed(track, offset, L, fade_in=0.6, fade_out=0.0)
        elif mode == "hit":
            piece = bed(track, 0.0, L, fade_in=0.01, fade_out=0.8)   # opening hit on the title plate
        else:
            piece = bed(track, off, L, fade_in=0.5, fade_out=0.6)
        want = i1 - i0
        piece = piece[:want] if len(piece) >= want else np.pad(piece, ((0, want - len(piece)), (0, 0)))
        m_rms = rms_db(piece)
        # per-sample gain: pauses louder, speech ducked
        idx = np.arange(i0, i1)
        sv = s_env[np.minimum(idx // hop, nf - 1)]
        rel = pause_rel * (1 - sv) + speech_rel * sv
        if mode == "hit":
            in_title = (idx / SR) < title[0][1]
            rel = np.where(in_title, title_rel, rel)
        if mode == "outro":
            swell = np.clip(((idx / SR) - (total - 4.5)) / 3.0, 0, 1) * 6.0   # gentle swell into the final chord
            rel = rel + swell
        g = V + rel - m_rms
        music[i0:i1] = piece
        gain_db[i0:i1] = g
    # ---- gate: music only where the voice-over is (NARR) or on the title plate
    allowed = np.isin(k_f, ["NARR", "TITLE"]).astype(np.float32)
    ctrl = np.minimum(allowed, np.concatenate([allowed[15:], np.repeat(allowed[-1:], 15)]))   # close 150 ms before each cut
    ramp = smooth_env(ctrl, 100, 0.30, 0.03)                                                  # reopen over ~300 ms
    t_s = np.arange(n) / SR
    gate = np.interp(t_s, t_f, ramp).astype(np.float32)
    lin = (10 ** (gain_db / 20)).astype(np.float32) * gate
    mix = orig + music * lin[:, None]
    # ---- numbers
    if verbose:
        msk = np.repeat(active, hop)[:n]
        voice_rms = rms_db(orig[:len(msk)][msk]) if msk.any() else float("nan")
        music_rms = rms_db((music * lin[:, None])[:len(msk)][msk]) if msk.any() else float("nan")
        unchanged = np.isin(k_f, ["SOT", "BUMPER", "BIDEN"])
        er = np.convolve(unchanged.astype(int), np.ones(11, int), 'same') == 11      # ignore 50 ms at every boundary
        um = np.repeat(er, hop)[:n]
        diff = float(np.abs(mix[:len(um)][um] - orig[:len(um)][um]).max()) if um.any() else 0.0
        print(f"under speech: voice {voice_rms:.1f} dB, music {music_rms:.1f} dB  ->  music is {voice_rms - music_rms:.1f} dB below the voice")
        print(f"max change inside SOT / bumper / Biden audio: {diff:.2e} (0 = untouched)")
        if um.any() and diff > 1e-3:
            dd = np.abs(mix[:len(um)] - orig[:len(um)]).max(1) * um
            top = np.argsort(dd)[-3:]
            print("   worst leak at:", [(round(float(t) / SR, 2), str(kind[min(int(t / SR * seg.FPS), len(kind) - 1)])) for t in top])
        print(f"peak after mix: {np.abs(mix).max():.3f}")
    if stem:                                    # music-only stem, for checking where it plays
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0", stem],
                       input=np.ascontiguousarray(music * lin[:, None], dtype=np.float32).tobytes(), check=True)
    # ---- encode: video stream copied, audio AAC with a safety limiter
    with tempfile.NamedTemporaryFile(suffix=".f32", delete=False) as tf:
        tf.write(np.ascontiguousarray(mix, dtype=np.float32).tobytes())
        tmp = tf.name
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "alimiter=limit=0.95:level=disabled",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    finally:
        os.remove(tmp)
    return out_path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--variant", type=int, default=1, choices=[1, 2], help="which of the two Suno takes of every track")
    ap.add_argument("--stem", default=None, help="also write the music-only track (wav) here")
    ap.add_argument("--pause-rel", type=float, default=-11.0, help="music level vs the voice, dB, in pauses")
    ap.add_argument("--speech-rel", type=float, default=-19.0, help="music level vs the voice, dB, under speech")
    a = ap.parse_args()
    print(run(a.video, a.out, a.variant, a.pause_rel, a.speech_rel, stem=a.stem))
