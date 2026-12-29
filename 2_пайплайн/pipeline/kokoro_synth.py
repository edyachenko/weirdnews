#!/usr/bin/env python
"""Local Kokoro TTS for tts.py (edge-tts fallback). Runs in its own venv: ~/pet-projects/weirdnews-kokoro (override: WEIRDNEWS_KOKORO_DIR).

  python kokoro_synth.py --text "..." --voice am_michael --speed 0.92 --wav out.wav --words out.json
Writes a 24 kHz wav and the word list [{text,start,end}] (seconds) from Kokoro's token timestamps.
"""
import argparse
import json

import numpy as np
import soundfile as sf
import torch
from kokoro import KPipeline

torch.set_num_threads(2)   # a render runs many of these; unbounded torch threads pushed the Mac's load past 100

SR = 24000
ap = argparse.ArgumentParser()
ap.add_argument("--text", required=True)
ap.add_argument("--voice", default="am_michael")
ap.add_argument("--speed", type=float, default=0.95)
ap.add_argument("--wav", required=True)
ap.add_argument("--words", required=True)
a = ap.parse_args()

pipe = KPipeline(lang_code=a.voice[0])
audio, words, t0 = [], [], 0.0
for r in pipe(a.text, voice=a.voice, speed=a.speed):
    audio.append(r.audio.numpy() if hasattr(r.audio, "numpy") else np.asarray(r.audio))
    n = len(audio[-1]) / SR
    toks = [t for t in (r.tokens or []) if t.text.strip() and not all(c in ".,!?;:—-'\"" for c in t.text.strip())]
    if toks and all(getattr(t, "start_ts", None) is not None and getattr(t, "end_ts", None) is not None for t in toks):
        words += [{"text": t.text, "start": t0 + t.start_ts, "end": t0 + t.end_ts} for t in toks]
    else:   # no token timing: spread this segment's words by character count
        ws = r.graphemes.split()
        tot = sum(len(w) for w in ws) or 1
        c = 0
        for w in ws:
            words.append({"text": w, "start": t0 + n * c / tot, "end": t0 + n * (c + len(w)) / tot})
            c += len(w)
    t0 += n
sf.write(a.wav, np.concatenate(audio), SR)
json.dump(words, open(a.words, "w"))
