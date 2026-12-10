"""Exercise the documented walkthrough and check the original files."""

import subprocess
import sys
import unittest
from pathlib import Path


class WalkthroughTest(unittest.TestCase):
    def test_fixed_contract_and_unchanged_inputs(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        inputs = [
            examples / name
            for name in (
                "contracts.failing.json",
                "roots.example.json",
                "fixtures/web/package.json",
            )
        ]
        before = [path.read_bytes() for path in inputs]
        run = subprocess.run(
            [sys.executable, str(examples / "walkthrough.py")],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(before, [path.read_bytes() for path in inputs])
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stderr, "")
        self.assertEqual(
            [line.split()[-3:] for line in run.stdout.splitlines() if "exit " in line],
            [
                ["value_missing", "exit", "1"],
                ["empty_string", "exit", "1"],
                ["nonempty_string", "exit", "0"],
            ],
        )
