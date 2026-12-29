#!/usr/bin/env python3
"""Contact sheets for picking footage by eye.

  python3 contact_sheet.py folder <dir_with_clips> <out.jpg> [--key PREFIX] [--at 1.5]
      one frame per clip (sorted by name), each labelled PREFIX + index → also writes <out>.json
      mapping labels to file paths, so an EDL can reference shots by label.
  python3 contact_sheet.py video <clip.mp4> <out.jpg> [--step 3]
      ~48 timestamped frames across one long video, to find the 5 seconds worth taking.

Timestamps from the `fps` filter drift by a few seconds on handheld footage — confirm the moment on
the draft render (qa_sheet.py) before the final.
"""
import glob, json, os, subprocess, sys, tempfile

FONT = next((f for f in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if os.path.exists(f)), None)


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def label(text):
    if not FONT:
        return ""
    return f",drawtext=fontfile='{FONT}':text='{text}':x=6:y=6:fontsize=24:fontcolor=yellow:box=1:boxcolor=black@0.6"


mode, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
if mode == "folder":
    files = sorted(f for f in glob.glob(os.path.join(src, "*.mp4")) + glob.glob(os.path.join(src, "*.mov"))
                   if not os.path.basename(f).startswith("._"))
    key, at = arg("--key", "s"), arg("--at", "1.5")
    tmp = tempfile.mkdtemp()
    index = {}
    for i, f in enumerate(files):
        k = f"{key}{i:02d}"
        index[k] = f
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", at, "-i", f, "-frames:v", "1",
                        "-vf", "scale=480:-2" + label(k), "-q:v", "4", f"{tmp}/{i:03d}.jpg"])
    rows = (len(files) + 5) // 6
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-framerate", "1", "-i", f"{tmp}/%03d.jpg",
                    "-vf", f"tile=6x{rows}:padding=4", "-frames:v", "1", "-q:v", "4", out])
    json.dump(index, open(out.rsplit(".", 1)[0] + ".json", "w"), indent=0)
    print(f"{len(files)} clips → {out}")
elif mode == "video":
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout)
    n = max(1, min(48, int(dur // float(arg("--step", "3")))))
    step = dur / n
    ts = label("%{pts\\:hms}").replace("fontsize=24", "fontsize=22")
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", src, "-vf",
                    f"fps=1/{step:.3f},scale=400:-2{ts},tile=6x{(n + 5) // 6}:padding=3", "-frames:v", "1",
                    "-q:v", "4", out])
    print(f"{os.path.basename(src)} {dur:.0f}s, a frame every {step:.1f}s → {out}")
else:
    sys.exit(__doc__)
