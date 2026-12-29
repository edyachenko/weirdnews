#!/usr/bin/env python3
"""Word-level timings of a voiceover → JSON (+ SRT next to it).

Usage:
  python3 transcribe.py <voice.mp3> <words.json> [--model small.en]

Needs faster-whisper (e.g. `uv venv wenv && VIRTUAL_ENV=wenv uv pip install faster-whisper`, then run
with wenv/bin/python). Audio is decoded with ffmpeg here: recent PyAV builds break faster-whisper's own
decoder (`metadata_errors` TypeError).
"""
import json, subprocess, sys

import numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "small.en"
raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "16000",
                      "-f", "f32le", "-"], capture_output=True, check=True).stdout
segs, _ = WhisperModel(model, device="cpu", compute_type="int8").transcribe(
    np.frombuffer(raw, np.float32), word_timestamps=True, beam_size=5)
res = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
        "words": [[round(w.start, 2), round(w.end, 2), w.word.strip()] for w in s.words]} for s in segs]
json.dump(res, open(out, "w"), indent=1)


def ts(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h:02d}:{m:02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)):03d}"


with open(out.rsplit(".", 1)[0] + ".srt", "w") as f:
    for i, s in enumerate(res, 1):
        f.write(f"{i}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['text']}\n\n")
for s in res:
    print(f"{s['start']:7.2f} {s['end']:7.2f}  {s['text']}")
