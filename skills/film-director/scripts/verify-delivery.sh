#!/bin/sh
# Decode the complete first video and optional first audio. FFmpeg reports to stderr.
set -eu
test "$#" -eq 1 && test -f "$1" || { echo "Usage: verify-delivery.sh FILE" >&2; exit 2; }
exec ffmpeg -nostdin -hide_banner -nostats -xerror -abort_on empty_output \
  -i "$1" -map 0:v:0 -map '0:a:0?' -vf vfrdet -af ebur128=peak=true:framelog=verbose -f null -
