# Use HyperFrames for graphics that must stay editable

Use when a screen demonstration, moving type, dialogue or brand timing may change independently from the filmed or rendered world. A static title or a pure location film may need only the existing editor.

1. Inspect the project's local packages, renderer, asset paths, fonts and timeline convention. Reuse the lockfile. Keep a single cue list with start frame, exclusive end, speaker, copy, position, layer and asset. Include deliberate clean intervals.
2. For a GSAP composition, use a paused, seekable timeline driven by the same frame clock as the print. Sample frame n at n divided by the exact frame rate. Initialize visibility, load the actual fonts and artwork, and avoid wall-clock timers. Seek out of order to catch state leaking between cues.
3. Render graphics to a separate transparent layer or full-frame card as appropriate. Inspect alpha edges over light and dark backgrounds. Keep display graphics registered through any camera moves. Rebuild guides if a plate change affects what an actor must look at.
4. At output size, inspect the frames before, on and after each change. Read the longest line at speed. Does motion direct attention to the right result? Does the picture make a label redundant? Keep captions accessible. Protect approved marks and their proportions.
5. For a text-only revision, regenerate the affected graphics and reassemble. Compare the new and old source plates across the timeline. Ensure changes stay in the intended intervals and the approved audio is preserved. Check the encoded cut too. Compression can alter neighboring decoded pixels even when the original plate stayed identical.

If unavailable, keep the same cue list and use a suitable local compositor. State which renderer actually ran.
