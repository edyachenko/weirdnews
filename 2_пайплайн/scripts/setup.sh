#!/usr/bin/env bash
# One-time setup on a fresh machine (macOS): tools, the MoneyPrinterTurbo venv, the Kokoro voice, .env.
# Safe to run again: it skips what is already there.
set -euo pipefail
cd "$(dirname "$0")/../.."
REPO="$PWD"

command -v ffmpeg >/dev/null || brew install ffmpeg
command -v yt-dlp >/dev/null || brew install yt-dlp
command -v uv >/dev/null || brew install uv
command -v swiftc >/dev/null || echo "WARNING: no swiftc. Run 'xcode-select --install': thumbnails need it (cutout.swift)."

# MoneyPrinterTurbo lives outside the repo: an exFAT drive can't hold a venv (symlinks).
# Used only for its venv (edge-tts, Pillow, faster-whisper) and fonts. Pinned to the commit we tested.
MPT="${WEIRDNEWS_MPT_DIR:-$HOME/pet-projects/weirdnews-mpt/MoneyPrinterTurbo}"
MPT_COMMIT=ea03d5d51577757e5dc98bb8c90ccb1454137adc
if [ ! -d "$MPT" ]; then
  mkdir -p "$MPT"
  git -C "$MPT" init -q
  git -C "$MPT" remote add origin https://github.com/harry0703/MoneyPrinterTurbo.git
  git -C "$MPT" fetch -q --depth 1 origin "$MPT_COMMIT"
  git -C "$MPT" checkout -q FETCH_HEAD
fi
(cd "$MPT" && uv python install 3.11 && uv sync --frozen)

# Kokoro: the host voice of new episodes. The model (~330 MB) downloads on the first line it speaks.
KOKORO="${WEIRDNEWS_KOKORO_DIR:-$HOME/pet-projects/weirdnews-kokoro}"
if [ ! -x "$KOKORO/.venv/bin/python" ]; then
  mkdir -p "$KOKORO"
  uv venv --python 3.11 "$KOKORO/.venv"
fi
uv pip install -q --python "$KOKORO/.venv/bin/python" -r "$REPO/2_пайплайн/scripts/requirements-kokoro.txt"

[ -f .env ] || cp .env.example .env
echo "Done. Optional: fill in .env (PEXELS_API_KEY, GEMINI_API_KEY). Next: 2_пайплайн/scripts/doctor.sh"
