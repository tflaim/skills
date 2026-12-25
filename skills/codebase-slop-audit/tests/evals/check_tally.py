#!/usr/bin/env python3
"""Regression check: protected ranges veto removals across groups."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("tally", Path(__file__).parents[1] / "scripts/tally.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def finding(kind, start, end, verdict, risk="low"):
    return dict(type=kind, file="src/a.js", start=start, end=end, verdict=verdict, risk=risk)

findings = [finding("dead-code", 1, 8, "removable"),
            finding("wrapper", 2, 5, "removable", "high"),
            finding("public-api", 3, 4, "needed"),
            finding("dynamic-call", 5, 6, "unproven")]
for order in (findings, list(reversed(findings))):
    groups, total = module.tally(order)
    assert total == 4, (groups, total)
    assert groups[("wrapper", "high")][0] == 1
    assert groups[("dead-code", "low")][0] == 3
print("Tally overlap and veto regression passed.")
