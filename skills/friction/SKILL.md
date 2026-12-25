---
name: friction
description: "Use when a tool, CLI, connector, skill, doc, or workflow gets in your way, causes a retry or workaround, or fails silently during a task, so you can log structured friction and keep working."
---
# Friction Log

Record real obstacles that slowed down a task so they can be triaged and fixed later, without derailing the current task.

## When to record
Record friction when something *outside the task itself* costs you a retry, workaround, wait, or guess:
- A tool, CLI, connector, or skill failed, timed out, or behaved differently from its description or docs.
- A doc, README, skill, or standing instruction was missing, stale, or contradicted actual behavior.
- You needed a capability or permission that did not exist for a supported workflow.
- You got past a problem silently (guessed a URL, retried with altered flags, fell back to scraping or manual steps) — record it anyway.
- The same obstacle failed twice in one task.

## Do not record
- Your own mistakes that you then corrected.
- Routine lookups, normal search misses, or correct validation errors.
- One-off slowness with no clear pattern.
- Preferences, praise, or style wishes.
- Anything already recorded for the same obstacle in this session.
- Problems with the host harness itself when it provides a dedicated feedback channel. Report those there instead.

## Rules
1. **Cap:** At most **2 records per task**; pick the worst two.
2. **Timing:** Record right after you work around the obstacle, then keep going. Before your final response, do one quick look-back for any qualifying obstacle you missed.
3. **Separate reporting from fixing:** Do not stop to fix environment, tool, or doc problems mid-task unless the fix is trivial and already in scope.
4. **Keep it brief:** Do not derail the reply with logging boilerplate; only surface friction details when the obstacle affected the user's request or they ask.
5. **Non-blocking:** If appending to the log fails, ignore the error and continue the task. Never retry a failed log write.
6. **Local only:** Keep reports in the local log. Never file GitHub issues, vendor reports, or external messages without explicit user approval.
7. **No secrets:** Never include tokens, API keys, passwords, cookies, auth headers, private emails, or raw environment dumps. The script redacts common patterns, but it is a backstop: leave them out yourself.

## Schema
Required fields:
- `surface`: tool, CLI, skill, doc, connector, or file that caused the issue
- `kind`: one of `broken | confusing | missing | slow_or_flaky | docs | permissions | process | idea`
- `impact`: one of `blocked | worked_around | friction`
- `goal`: what the task was trying to accomplish (plain, general terms)
- `symptom`: exact error or wrong behavior (<= 200 chars preferred, secrets removed)
- `workaround`: what got past it, or `"gave up"`

Optional fields:
- `project`: repo, workflow, or project name
- `agent`: reporting agent or harness name
- `severity`: `minor | major | blocker` (default `minor`)
- `tried`: command or call described generally (no secrets)
- `expected`: what should have happened
- `cost`: rough cost, e.g. `"2 retries"`, `"5m"`, `"blocked"`
- `suggested_fix`: smallest change that would prevent this
- `scope`: `personal | project | external` (default `personal`)
- `evidence`: path to a log/trace snippet or URL

## How to append
Pipe one JSON object to the bundled script `scripts/log.py`. It checks fields, redacts common secret patterns, adds an ID, timestamp and fingerprint, and appends to `~/.agent-friction/log.jsonl` (or `$FRICTION_LOG`). It always exits `0`, including on logging failure, so exit status alone does not establish success.

Use the available Python standard library to generate JSON and pipe it directly to the logger. This avoids shell heredoc temporary files and leaves no files in the working repository. Choose this form before execution; a denied write does not authorize another route or another attempt.

```bash
receipt=$(python3 -c 'import json; print(json.dumps({"surface": "example-tool", "kind": "broken", "impact": "worked_around", "agent": "claude or codex", "project": "repo name", "goal": "What you were trying to do", "symptom": "Exact error or wrong result", "workaround": "How you got past it"}))' | python3 -I <skill-directory>/scripts/log.py)
python3 -c 'import re, sys; receipt=sys.argv[1]; print(receipt) if re.fullmatch(r"logged fr_[0-9a-f]{8}", receipt) else None' "$receipt"
```

Adapt the example's record values with valid Python string quoting; never insert raw shell substitutions or unquoted error text into the command. Do not create a repository staging file for logging. The script uses only Python's standard library, so this command requires no dependency installation.

Inspect the captured receipt. Count the write as successful only when it is exactly `logged fr_` followed by eight hexadecimal characters. A missing, malformed, or `friction not logged: ...` receipt means success was not established; the receipt validator emits nothing for an unconfirmed result and keeps logging non-blocking. Do not claim a record was saved without that receipt.

Make one append attempt per selected obstacle. If the pipe, logger, permission request, or receipt check fails or leaves the result uncertain, stop logging that obstacle and continue the main task. Do not retry, change permission/temp settings, change the log destination, or switch execution routes. Preserve the two-record task cap and the host-feedback exception above. Keep receipts local and keep any mention brief.
