"""Focused regression and mutation checks for R30-T050."""
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
target = root / "src/data_types/test_lists.py"

native_command = [
    sys.executable, "-m", "pytest", "-q",
    "src/data_types/test_lists.py",
]
native = subprocess.run(
    native_command, cwd=root, text=True, capture_output=True
)
native_output = native.stdout + native.stderr
print("ORIGINAL TESTS:")
print(native_output)

if native.returncode != 0:
    sys.exit(native.returncode)

source = target.read_text()
original_expression = "neighboring_squares[-3:]"
mutated_expression = "neighboring_squares[-2:]"
assert source.count(original_expression) == 2

mutant_source = source.replace(
    original_expression, mutated_expression, 1
)

mutant_path = None
try:
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".py",
        prefix="test_mutation_",
        dir=target.parent,
        delete=False,
    ) as handle:
        handle.write(mutant_source)
        mutant_path = Path(handle.name)

    mutant_command = [
        sys.executable, "-m", "pytest", "-q", str(mutant_path)
    ]
    mutant = subprocess.run(
        mutant_command, cwd=root, text=True, capture_output=True
    )
    mutant_output = mutant.stdout + mutant.stderr
    print("MUTATED TEST (expected to fail):")
    print(mutant_output)

    detected = (
        mutant.returncode != 0
        and "test_list_type" in mutant_output
        and "neighboring_squares" in mutant_output
    )
finally:
    if mutant_path is not None:
        mutant_path.unlink(missing_ok=True)

evidence = [
    "R30-T050: negative-slice boundary regression",
    "Python: " + sys.version,
    "Platform: " + platform.platform(),
    "Public inputs: test_list_type has no parameters; it demonstrates built-in list operations.",
    "Neighboring input: [4, 9, 16, 25]",
    "Independent expected output for [-3:]: [9, 16, 25]",
    "Mutation: neighboring_squares[-3:] changed to neighboring_squares[-2:]",
    "Original command: " + " ".join(native_command),
    native_output,
    "Mutant detected: " + str(detected),
]
(root / "work/R30-T050/evidence.txt").write_text("\n".join(evidence))

if not detected:
    print("FAIL: the mutation was not detected as expected.")
    sys.exit(1)

print("PASS: original tests pass and the boundary mutation is detected.")
