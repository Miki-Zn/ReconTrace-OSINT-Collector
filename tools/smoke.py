"""Exercise the installed package in a disposable working directory."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def step(folder, expected, *args):
    result = subprocess.run([sys.executable, "-m", "recontrace", *args],
                            cwd=folder, text=True, capture_output=True, timeout=60)
    print(result.returncode, result.stdout.strip(), result.stderr.strip())
    if result.returncode != expected:
        raise SystemExit(f"Expected {expected} for {args}")
    if expected == 2 and not result.stderr.strip():
        raise SystemExit("Missing diagnostics")
    return result.stdout


def main():
    with tempfile.TemporaryDirectory(prefix="recontrace-smoke-") as work:
        step(work, 2, "--list")
        step(work, 0, "--domain", "draft.invalid", "--dir", "tests/fixtures", "--output-dir", "draft")
        step(work, 1, "--domain", "reviewed.invalid", "--dir", "tests/fixtures", "--simulate-timeout",
             "--include-broken", "--redact", "--output-dir", "partial")
        for name, count in (("draft", 5), ("partial", 6)):
            dossier = Path(work) / "reports" / name / "dossier.json"
            files = json.loads(dossier.read_text(encoding="utf-8"))["results"][3]["data"]["files"]
            if len(files) != count or sum(row["status"] == "SUCCESS" for row in files) != 5:
                raise SystemExit("Packaged fixtures did not load")
        listed = step(work, 0, "--list")
        if "draft " not in listed or "partial " not in listed:
            raise SystemExit("Missing snapshots")
        args = ("--diff", "draft", "partial", "--output-dir", "comparison-ci")
        step(work, 0, *args)
        step(work, 2, *args)
        path = Path(work) / "reports" / "comparison-ci"
        diff = json.loads((path / "diff.json").read_text(encoding="utf-8"))
        if not diff["mask_values"] or not diff["changes"] or not (path / "diff.html").is_file():
            raise SystemExit("Incomplete diff")


if __name__ == "__main__":
    main()
