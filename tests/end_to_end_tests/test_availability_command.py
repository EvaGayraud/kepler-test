import subprocess
import sys
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).parents[2] / "examples"

ALL_RULES_SCENARIO = """
cap: prod_a               | 99999-
cap: prod_b               | 777

ava t0: edf, prod_a       | 99999-

umm t1: edf, foo#1+prod_a | 12---1
umm t1: edf, bar#1+prod_a | -5-3--
umm t1: edf, foo#1+prod_b | 222
umm t1: rte, foo#1+prod_a | ----8-
ava t1: edf, prod_a       | 84969-

umm t2: edf, baz#1+prod_a | -1----
ava t2: edf, prod_a       | 88969-

umm t3: edf, foo#2+prod_a | --4---
ava t3: edf, prod_a       | 98569-
ava t3: edf, prod_b       | 555
ava t3: rte, prod_a       | 99991-
ava t1: edf, prod_a       | 84969-
"""
MATCHING_SCENARIO = "cap: prod_a | 9\nava t0: edf, prod_a | 9"
MISMATCHING_SCENARIO = "cap: prod_a | 9\nava t0: edf, prod_a | 8"


def run_command(*paths: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "availability", *map(str, paths)], capture_output=True, text=True, check=False
    )


def write_scenario(folder: Path, name: str, text: str) -> Path:
    path = folder / name
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("name", sorted(path.name for path in EXAMPLES.glob("*.txt")))
def test_that_availability_command_with_example_file_returns_0(name: str) -> None:
    # Given
    path = EXAMPLES / name

    # When
    result = run_command(path)

    # Then
    assert (result.returncode, result.stdout, result.stderr) == (0, f"{path}: OK\n", "")


def test_that_availability_command_with_all_rules_returns_0(tmp_path: Path) -> None:
    # Given
    path = write_scenario(tmp_path, "all_rules.txt", ALL_RULES_SCENARIO)

    # When
    result = run_command(path)

    # Then
    assert (result.returncode, result.stdout, result.stderr) == (0, f"{path}: OK\n", "")


def test_that_availability_command_with_several_files_returns_1(tmp_path: Path) -> None:
    # Given
    mismatching = write_scenario(tmp_path, "mismatching.txt", MISMATCHING_SCENARIO)
    matching = write_scenario(tmp_path, "matching.txt", MATCHING_SCENARIO)

    # When
    result = run_command(mismatching, matching)

    # Then
    assert (result.returncode, result.stdout, result.stderr) == (
        1,
        f"{mismatching}: line 2: ava t0: edf, prod_a: expected 8, got 9\n{matching}: OK\n",
        "",
    )


@pytest.mark.parametrize(
    ("text", "error"),
    [
        pytest.param("foo", "line 1: cannot parse 'foo'", id="malformed_line"),
        pytest.param("ava t0: edf, prod_a | 8", "No capacity known for unit prod_a", id="unknown_unit"),
        pytest.param(
            "cap: prod_a | 99\numm t0: edf, foo#1+prod_a | 1\nava t0: edf, prod_a | 89",
            "Message foo#1 has 1 slots, but the capacity of unit prod_a has 2",
            id="slot_count_mismatch",
        ),
    ],
)
def test_that_availability_command_with_invalid_scenario_returns_2(tmp_path: Path, text: str, error: str) -> None:
    # Given
    path = write_scenario(tmp_path, "invalid.txt", text)

    # When
    result = run_command(path)

    # Then
    assert (result.returncode, result.stdout, result.stderr) == (2, "", f"{path}: error: {error}\n")


def test_that_availability_command_with_missing_file_returns_2(tmp_path: Path) -> None:
    # Given
    path = tmp_path / "missing.txt"

    # When
    result = run_command(path)

    # Then
    assert result.returncode == 2
    assert "missing.txt: error:" in result.stderr
