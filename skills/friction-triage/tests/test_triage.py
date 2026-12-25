import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "triage.py"


class FrictionTriageTests(unittest.TestCase):
    def run_triage(self, args: list[str], log_path: Path) -> subprocess.CompletedProcess[str]:
        env = {**os.environ, "FRICTION_LOG": str(log_path), "PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), *args],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    def test_clusters_scores_closes_and_flags_regressions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "log.jsonl"
            records = [
                {
                    "id": "fr_00000001",
                    "ts": "2026-01-01T10:00:00+00:00",
                    "fingerprint": "aaaaaaaaaaaa",
                    "severity": "major",
                    "agent": "claude",
                    "project": "alpha",
                },
                {
                    "id": "fr_00000002",
                    "ts": "2026-01-01T11:00:00+00:00",
                    "fingerprint": "aaaaaaaaaaaa",
                    "severity": "minor",
                    "agent": "codex",
                    "project": "beta",
                },
            ]
            log_path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")

            listed = self.run_triage(["list"], log_path)
            self.assertEqual(listed.returncode, 0)
            payload = json.loads(listed.stdout)
            self.assertEqual(payload["total"], 2)
            self.assertEqual(payload["open"], 2)
            self.assertEqual(len(payload["clusters"]), 1)
            # count (2) * max severity major (2) * distinct (agent, project) pairs (2) = 8
            self.assertEqual(payload["clusters"][0]["score"], 8)
            self.assertFalse(payload["clusters"][0]["regression"])

            closed = self.run_triage(
                [
                    "close",
                    "--status",
                    "fixed",
                    "--blame",
                    "skill",
                    "--resolution",
                    "Updated docs and verified",
                    "fr_00000001",
                    "fr_00000002",
                ],
                log_path,
            )
            self.assertEqual(closed.returncode, 0)
            self.assertEqual(closed.stdout.strip(), "closed 2 as fixed")

            # Append a later record with the same fingerprint -> should flag regression
            with log_path.open("a", encoding="utf-8") as handle:
                handle.write(
                    json.dumps(
                        {
                            "id": "fr_00000003",
                            "ts": "2099-01-01T00:00:00+00:00",
                            "fingerprint": "aaaaaaaaaaaa",
                            "severity": "minor",
                            "agent": "claude",
                            "project": "alpha",
                        }
                    )
                    + "\n"
                )

            relisted = self.run_triage(["list"], log_path)
            self.assertEqual(relisted.returncode, 0)
            repayload = json.loads(relisted.stdout)
            self.assertEqual(repayload["open"], 1)
            self.assertTrue(repayload["clusters"][0]["regression"])

    def test_close_rejects_unknown_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "log.jsonl"
            log_path.write_text("", encoding="utf-8")
            result = self.run_triage(
                [
                    "close",
                    "--status",
                    "rejected",
                    "--blame",
                    "agent",
                    "--resolution",
                    "Noise",
                    "fr_deadbeef",
                ],
                log_path,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unknown ids: fr_deadbeef", result.stderr)


if __name__ == "__main__":
    unittest.main()
