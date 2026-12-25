import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_reply.py"


class DeepenPromptCheckerTests(unittest.TestCase):
    def run_checker(self, reply_text: str, workspace: Path) -> subprocess.CompletedProcess[str]:
        draft = workspace / "_draft.md"
        draft.write_text(reply_text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(draft), str(workspace)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_valid_reply_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "query.py").write_text("x = 1\n", encoding="utf-8")
            reply = """**Deeper, not bigger:** Measure actual query plans before indexing.
**Found:** `src/query.py` runs an unindexed scan on every request.

1. **What a top pro would do** — Capture EXPLAIN ANALYZE on production-like rows first.
2. **Rawest material** — `src/query.py` (found: `src/query.py`).
3. **Methods & tools** — `EXPLAIN (ANALYZE, BUFFERS)` on a seeded dump.
4. **What shows it's right (not you, not me)** — Plan switches from Seq Scan to Index Scan.

**Rewritten prompt:**
> **Deliverable:** One migration adding the composite index for `src/query.py`.
> **Start from:** `src/query.py` and a seeded 100k-row dump.
> **Method:** Capture `EXPLAIN (ANALYZE, BUFFERS)` before and after adding the index.
> **Done when:** Plan check fails if a Seq Scan remains; seen failing on the parent commit before the index.
> **Not in scope:** Rewriting the query layer or adding caching.

Run it now?
"""
            res = self.run_checker(reply, root)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_rejects_persona_line_and_trivial_self_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reply = """**Deeper, not bigger:** Example.

**Rewritten prompt:**
> You are a world-class staff engineer.
> **Deliverable:** A report.
> **Start from:** `missing/file.py`.
> **Method:** Review it.
> **Done when:** Fails if broken; seen failing against itself.
> **Not in scope:** Everything else.
"""
            res = self.run_checker(reply, root)
            self.assertGreater(res.returncode, 0)
            self.assertIn("FAIL  no persona line", res.stdout)
            self.assertIn("FAIL  seen failing on a real failure", res.stdout)
            self.assertIn("FAIL  cited paths exist", res.stdout)


if __name__ == "__main__":
    unittest.main()
