#!/bin/sh
# One row per displayed frame in presentation order. Row one represents edit frame zero.
set -eu
test "$#" -eq 1 && test -f "$1" || { echo "Usage: verify-timing.sh FILE" >&2; exit 2; }
exec ffprobe -v error -select_streams v:0 -show_frames \
  -show_entries frame=best_effort_timestamp_time,duration_time,repeat_pict:frame_side_data= \
  -of compact=p=0:nk=0 -i "$1"
