"""Run the same installed CLI rule against three states of a disposable fixture."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> int:
    examples = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        shutil.copytree(examples / "fixtures", root / "fixtures")
        shutil.copyfile(examples / "roots.example.json", root / "roots.json")
        manifest = root / "fixtures/web/package.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        command = [
            sys.executable,
            "-m",
            "repo_contract_check",
            "check",
            str(examples / "contracts.failing.json"),
            "--roots",
            str(root / "roots.json"),
            "--format",
            "json",
        ]
        print("Fixed rule: /scripts/not-configured must be a nonempty string.")
        for value, code, reason in [
            (None, 1, "value_missing"),
            ("   ", 1, "empty_string"),
            ("node --test", 0, "nonempty_string"),
        ]:
            if value is not None:
                data["scripts"]["not-configured"] = value
                manifest.write_text(json.dumps(data), encoding="utf-8")
            run = subprocess.run(command, capture_output=True, text=True, check=False)
            if run.stderr or run.returncode not in (0, 1):
                print(
                    "Inspection failed. Check the installation and example files.",
                    file=sys.stderr,
                )
                return 2
            report = json.loads(run.stdout)
            expected = {
                "repo": "web-example",
                "rule": "missing-verification-entry",
                "status": "fail" if code else "pass",
                "reason": reason,
            }
            if (
                run.returncode != code
                or report["errors"]
                or report["results"] != [expected]
            ):
                print("Unexpected result for the fixed rule.", file=sys.stderr)
                return 1
            label = "absent" if value is None else json.dumps(value)
            print(f"{label:16}  {reason:18}  exit {run.returncode}")
    print("All three outcomes matched. No project script ran.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
