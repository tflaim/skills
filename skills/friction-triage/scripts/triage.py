#!/usr/bin/env python3
"""List open friction clusters, or close records.

  triage.py list
  triage.py close --status fixed --blame skill --resolution "..." fr_1234abcd ...

log.jsonl is only ever appended to by reporters. Closures go to resolutions.jsonl,
so closing a record can't overwrite one that is being logged at the same moment.
"""
import argparse
import json
import os
import sys
from datetime import datetime

LOG_PATH = os.path.expanduser(os.environ.get("FRICTION_LOG") or "~/.agent-friction/log.jsonl")
RESOLUTIONS = os.path.join(os.path.dirname(LOG_PATH), "resolutions.jsonl")
WEIGHT = {"blocker": 3, "major": 2, "minor": 1}


def read(path):
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as lines:
            for number, line in enumerate(lines, 1):
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError
                    rows.append(row)
                except ValueError:
                    print("skipped bad line {} in {}".format(number, path), file=sys.stderr)
    return rows


def show():
    records = [r for r in read(LOG_PATH) if r.get("id") and r.get("ts")]
    closed = {r["id"]: r for r in read(RESOLUTIONS)}
    fixed_at = {}
    for r in records:
        done = closed.get(r["id"])
        if done and done["status"] == "fixed":
            key = r.get("fingerprint")
            when = datetime.fromisoformat(done["ts"])
            fixed_at[key] = max(when, fixed_at.get(key, when))
    groups = {}
    for r in records:
        if r["id"] not in closed:
            groups.setdefault(r.get("fingerprint"), []).append(r)
    clusters = []
    for key, rows in groups.items():
        reporters = {(r.get("agent"), r.get("project")) for r in rows}
        clusters.append({
            "fingerprint": key,
            "score": len(rows) * max(WEIGHT.get(r.get("severity"), 1) for r in rows) * len(reporters),
            "count": len(rows),
            "regression": key in fixed_at and any(datetime.fromisoformat(r["ts"]) > fixed_at[key] for r in rows),
            "records": rows,
        })
    clusters.sort(key=lambda c: (c["regression"], c["score"]), reverse=True)
    print(json.dumps({"log": LOG_PATH, "total": len(records), "open": sum(c["count"] for c in clusters),
                      "clusters": clusters}, indent=2, ensure_ascii=False))


def close(args):
    known = {r.get("id") for r in read(LOG_PATH)}
    unknown = [i for i in args.ids if i not in known]
    if unknown:
        sys.exit("unknown ids: " + ", ".join(unknown))
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    lines = "".join(json.dumps({"id": i, "ts": now, "status": args.status, "blame": args.blame,
                                "resolution": args.resolution}, ensure_ascii=False) + "\n" for i in args.ids)
    fd = os.open(RESOLUTIONS, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.write(fd, lines.encode("utf-8", "replace"))
    finally:
        os.close(fd)
    print("closed {} as {}".format(len(args.ids), args.status))


parser = argparse.ArgumentParser(description="Review the friction log.")
commands = parser.add_subparsers(dest="command", required=True)
commands.add_parser("list")
closer = commands.add_parser("close")
closer.add_argument("--status", required=True, choices=("fixed", "rejected", "duplicate", "wontfix"))
closer.add_argument("--blame", required=True,
                    choices=("environment", "instructions", "skill", "agent", "external", "unknown"))
closer.add_argument("--resolution", required=True)
closer.add_argument("ids", nargs="+")
options = parser.parse_args()
close(options) if options.command == "close" else show()
