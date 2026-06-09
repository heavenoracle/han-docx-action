import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import runner


class RunnerTests(unittest.TestCase):
    def test_discover_handles_directory_and_glob(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "nested").mkdir()
            first = root / "first.docx"
            second = root / "nested" / "second.DOCX"
            first.touch()
            second.touch()

            found = runner.discover(f"{root}\n{root}/**/*.DOCX")

        self.assertEqual([first, second], found)

    @mock.patch("runner.subprocess.run")
    def test_check_returns_json_and_status(self, run):
        run.return_value = mock.Mock(
            stdout='{"file":"paper.docx","findings":[]}', stderr="", returncode=0
        )

        payload, status = runner.check(Path("paper.docx"), "rules.json")

        self.assertEqual(0, status)
        self.assertEqual([], payload["findings"])
        self.assertEqual("-m", run.call_args.args[0][1])
        self.assertIn("--config", run.call_args.args[0])

    @mock.patch("runner.check")
    def test_main_writes_aggregate_report(self, check):
        check.return_value = (
            {
                "file": "paper.docx",
                "findings": [
                    {"rule": "example", "severity": "warning", "message": "example"}
                ],
            },
            0,
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "paper.docx").touch()
            report = root / "report.json"
            env = {
                "INPUT_PATHS": str(root),
                "INPUT_REPORT": str(report),
                "INPUT_CONFIG": "",
            }
            with mock.patch.dict(os.environ, env, clear=False):
                status = runner.main()
            payload = json.loads(report.read_text(encoding="utf-8"))

        self.assertEqual(0, status)
        self.assertEqual(1, payload["summary"]["files"])
        self.assertEqual(1, payload["summary"]["warnings"])

    def test_fail_on_empty(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.json"
            env = {
                "INPUT_PATHS": str(Path(directory) / "missing"),
                "INPUT_REPORT": str(report),
                "INPUT_CONFIG": "",
                "INPUT_FAIL_ON_EMPTY": "true",
            }
            with mock.patch.dict(os.environ, env, clear=False):
                status = runner.main()

        self.assertEqual(1, status)


if __name__ == "__main__":
    unittest.main()
