#!/usr/bin/env bash
# film_cut.sh <frames folder of film.py> <out.mp4>: the clips one after the other with their names, 15 pictures a second
set -euo pipefail
D=$(realpath "$1"); L=$(mktemp); P=$(mktemp -d); trap 'rm -rf "$L" "$P"' EXIT; i=0
for s in "idle_2:Standing: it paws, looks round, the captive pulls" "run_1:Walking" "melee_1:Right claw" "melee_2:Left claw" "melee_3:Rears up and slams down" "fire_overlay_right:Firing" "die:Death 1" "die_2:Death 2"; do
  n=${s%%:*}; t=${s#*:}; printf '%s' "$t" > "$P/$i.txt"
  ffmpeg -y -loglevel error -framerate 15 -i "$D/${n}_%04d.jpg" -vf "drawtext=textfile=$P/$i.txt:x=24:y=18:fontsize=34:fontcolor=white:borderw=3:fontfile=/usr/share/fonts/open-sans/OpenSans-Bold.ttf" -c:v libx264 -crf 20 -pix_fmt yuv420p "$P/$i.mp4"; echo "file '$P/$i.mp4'" >> "$L"; i=$((i+1)); done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$L" -c copy -movflags +faststart "$2"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$2"
