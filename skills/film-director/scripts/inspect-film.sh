#!/bin/sh
# Inspect all streams and count decoded frames. Input is a trusted local file.
set -eu
test "$#" -eq 1 && test -f "$1" || { echo "Usage: inspect-film.sh FILE" >&2; exit 2; }
exec ffprobe -v error -count_frames -show_streams -show_format -of json -i "$1"
