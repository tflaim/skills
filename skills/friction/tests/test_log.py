import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "log.py"


class FrictionLogTests(unittest.TestCase):
    def run_logger(self, payload: str, log_path: Path) -> subprocess.CompletedProcess[str]:
        env = {**os.environ, "FRICTION_LOG": str(log_path), "PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT)],
            input=payload,
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    def test_appends_valid_record_and_prints_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "log.jsonl"
            entry = {
                "surface": "example-cli",
                "kind": "broken",
                "impact": "worked_around",
                "goal": "List catalog entries",
                "symptom": "Command exited 2 on valid flag",
                "workaround": "Passed long flag instead",
            }
            result = self.run_logger(json.dumps(entry), log_path)
            self.assertEqual(result.returncode, 0)
            self.assertRegex(result.stdout.strip(), r"^logged fr_[0-9a-f]{8}$")
            lines = log_path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            saved = json.loads(lines[0])
            self.assertEqual(saved["surface"], "example-cli")
            self.assertEqual(saved["severity"], "minor")
            self.assertEqual(saved["scope"], "personal")
            self.assertEqual(len(saved["fingerprint"]), 12)

    def test_redacts_secrets_and_emails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "log.jsonl"
            entry = {
                "surface": "auth-helper",
                "kind": "confusing",
                "impact": "friction",
                "goal": "Authenticate request",
                "symptom": "Rejected token=supersecret123 for fixture@example.com",
                "workaround": "Refreshed local session",
            }
            result = self.run_logger(json.dumps(entry), log_path)
            self.assertEqual(result.returncode, 0)
            saved = json.loads(log_path.read_text(encoding="utf-8").splitlines()[0])
            self.assertNotIn("supersecret123", saved["symptom"])
            self.assertNotIn("fixture@example.com", saved["symptom"])
            self.assertIn("[REDACTED]", saved["symptom"])

    def test_invalid_record_exits_zero_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "log.jsonl"
            result = self.run_logger(json.dumps({"surface": "only-surface"}), log_path)
            self.assertEqual(result.returncode, 0)
            self.assertTrue(result.stdout.strip().startswith("friction not logged: missing"))
            self.assertFalse(log_path.exists())

    def test_fingerprint_normalizes_volatile_details(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "log.jsonl"
            base = {
                "surface": "sync-tool",
                "kind": "slow_or_flaky",
                "impact": "worked_around",
                "goal": "Fetch remote metadata",
                "workaround": "Retried once",
            }
            r1 = self.run_logger(json.dumps({**base, "symptom": "Timeout after 12s at https://example.com/a"}), log_path)
            r2 = self.run_logger(json.dumps({**base, "symptom": "Timeout after 45s at https://example.com/b"}), log_path)
            self.assertEqual(r1.returncode, 0)
            self.assertEqual(r2.returncode, 0)
            records = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(records[0]["fingerprint"], records[1]["fingerprint"])


if __name__ == "__main__":
    unittest.main()
