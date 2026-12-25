# Assemble, inspect, deliver

Keep original exposures, graphics, mix and delivery separate. Use the intended rate throughout, including any frame-rate conversion. Plan visual holds deliberately. Track the first picture frame, audio offset, duration and last frame. Keep the original frame dimensions and color treatment through intermediates unless a conversion is intended. Export to a new path. Reopen the encoded file.

## Inspect a trusted local print

Run from the skill directory with FFmpeg and FFprobe available. Set PRINT to the absolute movie path and CUT to the first frame of the incoming shot, starting at zero. Check the commands' exit status. Use a fresh private output directory.

~~~sh
OUT=$(mktemp -d)
scripts/inspect-film.sh "$PRINT" > "$OUT/streams.json"
scripts/verify-timing.sh "$PRINT" > "$OUT/frames.txt"
scripts/verify-delivery.sh "$PRINT" 2> "$OUT/decode.log"
FIRST=$(( CUT > 6 ? CUT - 6 : 0 ))
scripts/check-continuity.sh "$PRINT" "$FIRST" "$OUT/join.png"
~~~

- **Streams.** Compare codec, dimensions, pixel aspect, color tags, counted frames, exact rate, start and duration with the edit. Inspect audio rate, channels and timing, or confirm the intended absence of audio. Check every intended track separately when there are several.
- **Timing.** Read the presentation timestamps around each important cue. Compare intervals with the edit clock, allowing for the container time base. An even stream can still contain repeated images, uneven motion or an accidental speed change. Inspect decoded frames at speed.
- **Decode.** Check for errors and compare the log's variability, loudness and peak measurements with the brief. This helper decodes the first video and optional first audio. For a protected score, compare the unmixed original when relevant and the actual delivered audio. Check the final sound attack, silence and last frame against the plan.
- **Continuity.** Open the sheet and read across each row. It shows up to twelve consecutive frames starting at FIRST. Unfilled end tiles are padding. Repeat with new output names across the whole action. Sample a native-resolution crop for fingers, labels, edges and contact. A scene detector can miss a change between two dark cards. Check their actual artwork at both boundaries.

These commands collect evidence. A zero exit means the command ran successfully. It cannot approve the timing, story, mix or spatial continuity. If a tool is missing, use a local equivalent or state the missing check.

## Hand off

Check the precise file to be linked. Keep the requested playable version easy to find, preserve prior cuts and provide the editable project with a short rebuild recipe. Reopen sources or try a reprint in a fresh location. State which you verified. Keep secrets, temporary downloads and unrestricted third-party redistribution out of the handoff.
