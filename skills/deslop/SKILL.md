---
name: deslop
license: LICENSE
description: Use when editing, reviewing, or rewriting text that sounds AI-generated, or when asked to humanize text while preserving the author's voice, facts, and structure. Triggers include em dashes, colon or bold-label lead-ins, negation-correction framing ("This isn't X. This is Y."), sycophantic or promotional tone, and stock AI vocabulary ("delve", "leverage", "landscape").
---

# Deslop

Make AI-sounding text read like a person wrote it, without changing what it says.

1. **Rewrite**: keep the author's structure, don't add, drop, or change names, numbers, dates, or claims, no em dashes, fix the smallest span that solves a specific problem, and undo edits that only make the text smoother.
2. **Check** the result against the detector catalog in [reference/detectors.md](reference/detectors.md) and fix the hits, except inside quoted text, code, or names. If a `talk-normal` skill is installed alongside this one, its lint script can do this pass mechanically.
3. **Return** only the rewritten text.

When the user asks only to review or audit text, report the detector hits instead of rewriting.

The full detector catalog from the earlier version of this skill is in [reference/detectors.md](reference/detectors.md). Use it to explain why a line reads as AI, not as a checklist to apply to every sentence. In a blind test, applying the whole catalog flattened the author's voice.

Detectors 1-24 in that catalog are based on [humanizer](https://github.com/blader/humanizer) by blader, licensed under MIT. License: [MIT](LICENSE).
