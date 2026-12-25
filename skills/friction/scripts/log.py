#!/usr/bin/env python3
"""Append one friction record, read as a JSON object on stdin, to the local log.

Always exits 0 so a logging failure can't derail a task. Prints what happened.
"""
import hashlib
import json
import os
import re
import secrets
import sys
from datetime import datetime

LOG_PATH = os.path.expanduser(os.environ.get("FRICTION_LOG") or "~/.agent-friction/log.jsonl")
REQUIRED = ("surface", "kind", "impact", "goal", "symptom", "workaround")
OPTIONAL = ("project", "agent", "severity", "tried", "expected", "cost", "suggested_fix", "scope", "evidence")
CHOICES = {
    "kind": ("broken", "confusing", "missing", "slow_or_flaky", "docs", "permissions", "process", "idea"),
    "impact": ("blocked", "worked_around", "friction"),
    "severity": ("minor", "major", "blocker"),
    "scope": ("personal", "project", "external"),
}
DEFAULTS = {"severity": "minor", "scope": "personal", "project": "global", "agent": "unknown"}
RED = "[REDACTED]"
SECRETS = [(re.compile(p, re.I | re.S), r) for p, r in (
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(-----END [A-Z ]*PRIVATE KEY-----|\Z)", RED),
    (r"\b((?:set-)?cookie|(?:proxy-)?authorization)(\"?\s*[:=]\s*)[^\r\n]+", r"\1\2" + RED),
    (r"\b(bearer|basic)\s+[a-z0-9._~+/=\-]{8,}", r"\1 " + RED),
    (r"(://)[^/\s:@]*:[^/\s@]+@", r"\1" + RED + "@"),
    (r"([a-z0-9_\-]*(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key)[a-z0-9_\-]*"
     r"[\"']?\s*[:=]\s*)(\"[^\"]*\"|'[^']*'|[^\s,;&]+)", r"\1" + RED),
    (r"\b(sk|pk|rk)[-_][a-z0-9_\-]{16,}", RED),
    (r"\bgithub_pat_[a-z0-9_]{16,}", RED),
    (r"\bgh[pousr]_[a-z0-9]{20,}", RED),
    (r"\bglpat-[a-z0-9_\-]{16,}", RED),
    (r"\bxox[a-z]-[a-z0-9\-]{10,}", RED),
    (r"\b(akia|asia)[0-9a-z]{16}\b", RED),
    (r"\baiza[0-9a-z_\-]{30,}", RED),
    (r"\beyj[a-z0-9_\-]+\.[a-z0-9_\-]+(\.[a-z0-9_\-]*)?", RED),
    (r"[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}", RED),
)]


def redact(text):
    for pattern, replacement in SECRETS:
        text = pattern.sub(replacement, text)
    return text


def normalize(text):
    """Drop the parts of an error that vary between occurrences."""
    text = text.lower()
    text = re.sub(r"\b[a-z][a-z0-9+.\-]*://[^\s\"'<>)]+", "<url>", text)
    text = re.sub(r"(?<![\w<])(?:~|\.{1,2})?/[^\s\"':,;)]+", "<path>", text)
    text = re.sub(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", "<x>", text)
    text = re.sub(r"\b(?=[0-9a-f]*\d)[0-9a-f]{7,}\b", "<x>", text)
    text = re.sub(r"\d+(?:\.\d+)*", "<x>", text)
    return " ".join(text.split())


def build(entry):
    if not isinstance(entry, dict):
        raise ValueError("expected a JSON object")
    missing = [k for k in REQUIRED if not str(entry.get(k) or "").strip()]
    if missing:
        raise ValueError("missing " + ", ".join(missing))
    merged = {**DEFAULTS, **{k: v for k, v in entry.items() if v not in (None, "")}}
    clean = {k: redact(str(merged[k])) for k in REQUIRED + OPTIONAL if k in merged}
    for key, allowed in CHOICES.items():
        if clean[key] not in allowed:
            raise ValueError("{} must be one of {}".format(key, ", ".join(allowed)))
    source = "|".join((clean["surface"].lower().strip(), clean["kind"], normalize(clean["symptom"])))
    return {
        "id": "fr_" + secrets.token_hex(4),
        "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
        "fingerprint": hashlib.sha256(source.encode()).hexdigest()[:12],
        **{k: v[:200 if k == "symptom" else 1000] for k, v in clean.items()},
    }


def main():
    try:
        record = build(json.load(sys.stdin))
        os.makedirs(os.path.dirname(LOG_PATH), mode=0o700, exist_ok=True)
        fd = os.open(LOG_PATH, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8", "replace"))
        finally:
            os.close(fd)
        print("logged " + record["id"])
    except Exception as error:  # a logging failure must never fail the task
        print("friction not logged: {}".format(error))


if __name__ == "__main__":
    main()
