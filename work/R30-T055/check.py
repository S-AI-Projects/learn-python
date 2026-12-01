"""Focused deterministic checks for R30-T055."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
command = [
    sys.executable, "-m", "pytest", "-q",
    "src/standard_libraries/test_json.py",
]
result = subprocess.run(command, cwd=root, text=True, capture_output=True)
output = result.stdout + result.stderr

evidence = [
    "R30-T055: test_json repeatability and input isolation",
    f"Python: {sys.version}",
    "External dependencies: none; json is a pure standard-library operation.",
    "Command: " + " ".join(command),
    output,
    f"Exit code: {result.returncode}",
]
(root / "work/R30-T055/evidence.txt").write_text("\n".join(evidence))
print("\n".join(evidence))
sys.exit(result.returncode)
