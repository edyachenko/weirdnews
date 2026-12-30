#!/usr/bin/env bash
# Download the finished .mp4 files (they are not in Git) from the owner's Google Drive into 3_продакшн/.
#   bash 2_пайплайн/scripts/fetch_videos.sh            # all finished videos
#   bash 2_пайплайн/scripts/fetch_videos.sh 22 16      # only these episode numbers
#   RCLONE_REMOTE=mydrive bash ...                     # rclone remote name, default "dreamlab"
# Needs rclone signed in to a Google account that can open the folder (see 4_доки/STATE.md, "Де взяти відео").
# Without rclone: open the folder link from STATE.md in a browser and download by hand.
cd "$(dirname "$0")/../.." || exit 1
REMOTE="${RCLONE_REMOTE:-dreamlab}"
FOLDER_ID="10qY14wKCIr4sL-PBHgW58lDD_rif7IZ4"      # owner's Drive folder; videos sit in gotovi/weird-news-usa/
SRC="$REMOTE:gotovi/weird-news-usa"
command -v rclone >/dev/null || { echo "rclone is not installed: brew install rclone, or download in a browser (link in 4_доки/STATE.md)"; exit 1; }
rclone listremotes | grep -qx "$REMOTE:" || { echo "rclone has no remote '$REMOTE'. Create one: rclone config create $REMOTE drive scope=drive.readonly   (the owner signs in himself), or set RCLONE_REMOTE"; exit 1; }
inc=()
if [ $# -eq 0 ]; then inc=(--include "*.mp4"); else for n in "$@"; do inc+=(--include "${n}_*/*.mp4"); done; fi
rclone copy "$SRC" 3_продакшн --drive-root-folder-id "$FOLDER_ID" "${inc[@]}" --progress || { echo "Download failed: the signed-in Google account probably cannot open the folder. Ask the owner to share it with this account."; exit 1; }
echo "Now in 3_продакшн:"; ls -lh 3_продакшн/*/*.mp4 2>/dev/null | awk '{print $5, $9}'
