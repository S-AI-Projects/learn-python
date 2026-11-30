"""Run the class definition test and save evidence."""

import importlib.metadata
import subprocess
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TEST_FILE = ROOT / "src/classes/test_class_definition.py"
EVIDENCE_FILE = Path(__file__).resolve().parent / "evidence.txt"


def main():
    try:
        pytest_version = importlib.metadata.version("pytest")
    except importlib.metadata.PackageNotFoundError:
        pytest_version = "Not installed"

    command = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        str(TEST_FILE),
    ]

    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    evidence = f"""R30-T052: Class Definition Test Evidence

Date and time: {datetime.now().isoformat(timespec="seconds")}

SUPPORTED INPUTS
- Default class attribute: name = 'user'
- Empty string assigned to an instance name.
- Custom string assigned to an instance name.

EXPECTED AND VERIFIED OUTPUTS
1. Default name 'user':
   say_hello() -> 'Hello user'
   say_goodbye() -> 'Goodbye user'

2. Empty string name '':
   say_hello() -> 'Hello '
   say_goodbye() -> 'Goodbye '

3. Custom string name 'Megha':
   say_hello() -> 'Hello Megha'
   say_goodbye() -> 'Goodbye Megha'

BOUNDARIES AND UNSUPPORTED INPUTS
- Interior: ordinary custom string values.
- Boundary: empty string.
- Default boundary: class-level default name 'user'.
- Unsupported: non-string values have no documented rejection
  contract in this test. No specific exception or validation
  behaviour is assumed or tested.

MUTATION AND STATE
- The methods do not modify object state.
- Assigning name on an instance changes that instance's attribute.
- The class-level default remains 'user'.

EXTERNAL DEPENDENCIES
- No external services, files, or network access are required
  by GreetingClass or its methods.
- The methods use Python string concatenation.

TOOL VERSIONS
Python: {sys.version.replace(chr(32) + chr(10), chr(10)).rstrip()}
Pytest: {pytest_version}

COMMAND EXECUTED
{' '.join(command)}

ACTUAL PYTEST OUTPUT
{result.stdout}
{result.stderr}

EXIT CODE: {result.returncode}
STATUS: {"PASSED" if result.returncode == 0 else "FAILED"}
"""

    EVIDENCE_FILE.write_text(evidence, encoding="utf-8")

    print(evidence)
    print(f"Evidence saved to: {EVIDENCE_FILE}")

    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
