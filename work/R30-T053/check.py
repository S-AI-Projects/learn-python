"""Focused independent reference check for R30-T053."""

import importlib
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
TEST_FILE = ROOT / "src/additions/test_generators.py"
EVIDENCE = ROOT / "work/R30-T053/evidence.txt"

cases = [
    ([1, 1, 1, 10], [1, 1, 1, 10]),
    ([2, 2, 2, 11], [2, 2, 2, 11]),
    ([3, 3, 3, 12], [3, 3, 3, 12]),
    ([4, 4, 4, 13], [4, 4, 4, 13]),
    ([5, 5, 5, 14], [5, 5, 5, 14]),
    ([6, 6, 6, 15], [6, 6, 6, 15]),
    ([7, 7, 7, 16], [7, 7, 7, 16]),
    ([8, 8, 8, 17], [8, 8, 8, 17]),
    ([9, 9, 9, 18], [9, 9, 9, 18]),
    ([10, 10, 10, 20], [10, 10, 10, 20]),
    ([1, 5, 10, 20], [1, 5, 10, 20]),
    ([10, 5, 1, 10], [10, 5, 1, 10]),
    ([2, 4, 6, 12], [2, 4, 6, 12]),
    ([3, 6, 9, 15], [3, 6, 9, 15]),
    ([4, 8, 10, 18], [4, 8, 10, 18]),
    ([5, 1, 7, 19], [5, 1, 7, 19]),
    ([6, 2, 8, 11], [6, 2, 8, 11]),
    ([7, 3, 9, 13], [7, 3, 9, 13]),
    ([8, 4, 10, 16], [8, 4, 10, 16]),
    ([9, 2, 5, 17], [9, 2, 5, 17]),
]

command = [
    sys.executable, "-m", "pytest", "-q", str(TEST_FILE)
]
result = subprocess.run(
    command, cwd=str(ROOT), text=True,
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT
)

lines = [
    "R30-T053: Generator Reference Comparison Evidence",
    "Python: " + sys.version.replace("\n", " "),
    "pytest: " + pytest.__version__,
    "Runner command: python3 work/R30-T053/check.py",
    "Focused test command: " + " ".join(command),
    "",
    "PYTEST OUTPUT",
    result.stdout,
    "Pytest exit code: " + str(result.returncode),
    "",
    "INDEPENDENT REFERENCE COMPARISON",
    "The oracle is the supplied four-value sequence. lottery() is run",
    "with randint mocked; actual yielded values are captured separately.",
]

reference_ok = result.returncode == 0

if reference_ok:
    module = importlib.import_module("src.additions.test_generators")
    for index, (supplied, expected) in enumerate(cases, 1):
        with patch.object(module.random, "randint", side_effect=supplied):
            actual = list(module.lottery())
        matched = actual == expected
        reference_ok = reference_ok and matched
        lines.append(
            "Case {}: supplied={} expected={} actual={} result={}".format(
                index, supplied, expected, actual,
                "MATCH" if matched else "MISMATCH"
            )
        )

exit_code = 0 if reference_ok else 1
lines.extend([
    "",
    "Reference cases: {}".format(len(cases)),
    "Overall status: {}".format("PASSED" if exit_code == 0 else "FAILED"),
    "Overall exit code: {}".format(exit_code),
])

EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
EVIDENCE.write_text("\n".join(lines) + "\n", encoding="utf-8")

print(result.stdout)
print("Reference cases:", len(cases))
print("Evidence saved to:", EVIDENCE)
print("Exit code:", exit_code)
sys.exit(exit_code)
