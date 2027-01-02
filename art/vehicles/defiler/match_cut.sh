#!/usr/bin/env bash
# match_cut.sh <film of stage_film.py> <out.mp4> <start:seconds:title> ...: the scenes worth showing, in order, with plain titles (starts: what stage_film.py printed)
set -euo pipefail
I=$1 O=$2; shift 2; P=$(mktemp -d); trap 'rm -rf "$P"' EXIT; n=0
for s in "$@"; do a=${s%%:*}; r=${s#*:}; d=${r%%:*}; printf '%s' "${r#*:}" > "$P/$n.txt"
  ffmpeg -y -loglevel error -ss "$a" -t "$d" -i "$I" -an -vf "delogo=x=2:y=2:w=190:h=56,drawtext=textfile=$P/$n.txt:x=24:y=h-64:fontsize=36:fontcolor=white:borderw=3:fontfile=/usr/share/fonts/open-sans/OpenSans-Bold.ttf" -c:v libx264 -crf 20 -pix_fmt yuv420p -r 24 "$P/$n.mp4"; echo "file '$P/$n.mp4'" >> "$P/l"; n=$((n+1)); done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$P/l" -c copy -movflags +faststart "$O"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$O"
