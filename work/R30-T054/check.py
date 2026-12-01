from pathlib import Path
import platform
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
TEST = ROOT / "src/files/test_file_methods.py"
EVIDENCE = ROOT / "work/R30-T054/evidence.txt"

command = [
    sys.executable, "-m", "pytest", "-q", str(TEST)
]

result = subprocess.run(
    command, cwd=ROOT, capture_output=True, text=True
)

# Deliberately break an expected seek result in a temporary test copy.
source = TEST.read_text()
original = '("seek", (6,), 6)'
broken = '("seek", (6,), 999)'

if original not in source:
    raise SystemExit("Could not find mutation target.")

with tempfile.TemporaryDirectory() as temp:
    mutated = Path(temp) / "test_file_methods_mutated.py"
    mutated.write_text(source.replace(original, broken, 1))

    mutation = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(mutated)],
        cwd=ROOT, capture_output=True, text=True
    )

mutation_detected = mutation.returncode != 0
passed = result.returncode == 0 and mutation_detected

evidence = f"""R30-T054 Test Evidence

Python: {platform.python_version()}
Command: python3 work/R30-T054/check.py

Focused test command:
{' '.join(command)}

Focused test output:
{result.stdout}
{result.stderr}

Mutation test:
Deliberately changed expected seek result from 6 to 999.
Mutation detected: {mutation_detected}
Mutation test output:
{mutation.stdout}
{mutation.stderr}

Final result: {'PASS' if passed else 'FAIL'}
"""
EVIDENCE.write_text(evidence)

print(evidence)
print(f"Evidence saved to: {EVIDENCE}")

sys.exit(0 if passed else 1)
