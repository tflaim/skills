#!/usr/bin/env python3
"""Total slop findings, counting each line once even when several findings claim it."""
import argparse
import json
from collections import defaultdict
from pathlib import Path
import sys

RISKS = ("low", "medium", "high")
VERDICTS = ("removable", "needed", "unproven")

def load(path, repo):
    findings, lengths = [], {}
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
            name, start, end = item["file"], item["start"], item["end"]
            if not isinstance(item["type"], str) or not item["type"].strip():
                raise ValueError("type must be a nonempty string")
            if type(start) is not int or type(end) is not int:
                raise ValueError("start and end must be integers")
            if item["risk"] not in RISKS or item["verdict"] not in VERDICTS:
                raise ValueError(f"risk must be one of {RISKS} and verdict one of {VERDICTS}")
            target = (repo / name).resolve()
            if not target.is_relative_to(repo):
                raise ValueError(f"{name} is outside the repo")
            name = target.relative_to(repo).as_posix()
            if name not in lengths:
                lengths[name] = len(target.read_text(errors="replace").splitlines())
            if not 1 <= start <= end <= lengths[name]:
                raise ValueError(f"lines {start}-{end} are not in {name}, which has {lengths[name]}")
            findings.append({**item, "file": name})
        except (KeyError, TypeError, ValueError, OSError) as error:
            sys.exit(f"{path}:{number}: {error!r}")
    return findings

def tally(findings):
    """Give each line to its riskiest claim, so overlap never makes a group look safer."""
    veto = {(item["file"], line) for item in findings
            if item["verdict"] in ("needed", "unproven")
            for line in range(item["start"], item["end"] + 1)}
    owner = {}
    for item in sorted(findings, key=lambda f: -RISKS.index(f["risk"])):
        if item["verdict"] == "removable":
            for line in range(item["start"], item["end"] + 1):
                if (item["file"], line) not in veto:
                    owner.setdefault((item["file"], line), (item["type"], item["risk"]))
    groups = defaultdict(lambda: [0, set()])
    for (name, _), group in owner.items():
        groups[group][0] += 1
        groups[group][1].add(name)
    return groups, len(owner)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("findings", type=Path)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    args = parser.parse_args()
    findings = load(args.findings, args.repo.resolve(strict=True))
    groups, total = tally(findings)
    print("| Type | Risk | Lines | Files |\n| --- | --- | --- | --- |")
    for (kind, risk), (lines, files) in sorted(groups.items(), key=lambda g: -g[1][0]):
        print(f"| {kind} | {risk} | {lines} | {len(files)} |")
    counts = {v: sum(f["verdict"] == v for f in findings) for v in VERDICTS}
    print(f"\nRemovable lines, each counted once: {total}")
    print("Findings: " + ", ".join(f"{n} {v}" for v, n in counts.items()))

if __name__ == "__main__":
    main()
