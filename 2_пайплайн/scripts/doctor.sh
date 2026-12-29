#!/usr/bin/env bash
# Is this machine ready to make an episode? Checks tools and speaks one test line. Prints no secrets.
cd "$(dirname "$0")/../.." || exit 1
MPT="${WEIRDNEWS_MPT_DIR:-$HOME/pet-projects/weirdnews-mpt/MoneyPrinterTurbo}"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
bad=0
t() { if "${@:2}" >"$T/log" 2>&1; then echo "OK    $1"; else echo "FAIL  $1"; tail -3 "$T/log"; bad=1; fi; }
t "ffmpeg" ffmpeg -version
t "yt-dlp" yt-dlp --version
t "swiftc (thumbnails)" swiftc --version
t "fonts" test -f "$MPT/resource/fonts/BeVietnamPro-Bold.ttf"
t "python packages" uv run --project "$MPT" python -c "import edge_tts, PIL, numpy, faster_whisper"
t "music" python3 -c "import json,os;d='2_пайплайн/brand/music/';[os.stat(d+f) for v in json.load(open(d+'music.json')).values() for f in v]"
t "brand clips" test -f 2_пайплайн/brand/biden_end.mp4 -a -f 2_пайплайн/brand/ymca_1.mp4
t "Kokoro voice" uv run --project "$MPT" python -c "
import sys; sys.path.insert(0,'2_пайплайн/pipeline'); import tts
w=tts.synth_kokoro('Weird News is ready.','kokoro:am_michael','$T/v.mp3','-5%'); assert len(w)>=3, w"
[ -f .env ] && echo "OK    .env" || echo "NOTE  no .env (needed only for Pexels stock and Gemini research)"
exit $bad
