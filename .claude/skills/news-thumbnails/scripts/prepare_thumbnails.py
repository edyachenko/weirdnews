#!/usr/bin/env python3
"""Review + export helper for a folder of thumbnail images.

Usage:
  python3 prepare_thumbnails.py <folder> [--width 1920]

Writes into <folder>:
  _all.jpg          contact sheet of every image (3 per row, 640 px wide each)
  _phone.jpg        phone-size strip (each image 246 px wide — roughly the mobile feed size)
  youtube_jpg/*.jpg 16:9 JPGs scaled to --width (default 1920), quality stepped down until < 2 MB
Needs ffmpeg on PATH. Source images are never modified.
"""
import argparse, os, subprocess, sys

EXT = (".png", ".jpg", ".jpeg", ".webp")
LIMIT = 2 * 1024 * 1024


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *args], check=True)


def grid(files, out, w, cols):
    h = w * 9 // 16
    args, chains = [], []
    for i, f in enumerate(files):
        args += ["-i", f]
        chains.append(f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
                      f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black[v{i}]")
    n = len(files)
    if n == 1:
        ff(*args, "-filter_complex", chains[0], "-map", "[v0]", "-frames:v", "1", out)
        return
    layout = "|".join(f"{(i % cols) * w}_{(i // cols) * h}" for i in range(n))
    fc = ";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(n)) + \
        f"xstack=inputs={n}:layout={layout}:fill=black[o]"
    ff(*args, "-filter_complex", fc, "-map", "[o]", "-frames:v", "1", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--width", type=int, default=1920)
    a = ap.parse_args()
    folder = os.path.abspath(a.folder)
    files = sorted(os.path.join(folder, f) for f in os.listdir(folder)
                   if f.lower().endswith(EXT) and not f.startswith(("_", ".")))
    if not files:
        sys.exit(f"no images in {folder}")
    grid(files, os.path.join(folder, "_all.jpg"), 640, 3)
    grid(files, os.path.join(folder, "_phone.jpg"), 246, len(files))
    out = os.path.join(folder, "youtube_jpg")
    os.makedirs(out, exist_ok=True)
    for f in files:
        dst = os.path.join(out, os.path.splitext(os.path.basename(f))[0] + ".jpg")
        for q in (2, 3, 4, 5, 7, 9):
            ff("-i", f, "-vf", f"scale={a.width}:-2:flags=lanczos", "-q:v", str(q), dst)
            if os.path.getsize(dst) < LIMIT:
                break
        print(f"{os.path.basename(dst)}\t{os.path.getsize(dst) / 1048576:.2f} MB")
    print(f"-> {folder}/_all.jpg, _phone.jpg, youtube_jpg/")


if __name__ == "__main__":
    main()
