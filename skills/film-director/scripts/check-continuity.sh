#!/bin/sh
# Twelve consecutive frames for visual inspection. Left to right, top to bottom.
set -eu
test "$#" -eq 3 && test -f "$1" || { echo "Usage: check-continuity.sh FILE FIRST_FRAME NEW.png" >&2; exit 2; }
case "$2" in ''|*[!0-9]*) echo "Expected a nonnegative first frame" >&2; exit 2;; esac
case "$3" in *.png) ;; *) echo "Expected a new PNG path" >&2; exit 2;; esac
test ! -e "$3" && test ! -L "$3" || { echo "Choose a fresh output path" >&2; exit 2; }
exec ffmpeg -hide_banner -nostdin -v error -xerror -abort_on empty_output -n -i "$1" \
  -map 0:v:0 -vf "trim=start_frame=$2,trim=end_frame=12,scale=400:-2:flags=lanczos,tile=4x3:padding=3:color=gray" \
  -frames:v 1 -c:v png -update 1 "$3"
