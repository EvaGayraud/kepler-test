import subprocess
import sys

import pytest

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


def run_command(scenario: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-m", "availability", scenario], capture_output=True, text=True, check=False)


def test_that_availability_command_with_all_rules_returns_0() -> None:
    # Given
    scenario = ALL_RULES_SCENARIO

    # When
    result = run_command(scenario)

    # Then
    assert (result.returncode, result.stdout, result.stderr) == (0, "OK\n", "")


def test_that_availability_command_with_wrong_expectation_returns_1() -> None:
    # Given
    scenario = "cap: prod_a | 9\nava t0: edf, prod_a | 8"

    # When
    result = run_command(scenario)

    # Then
    assert (result.returncode, result.stdout, result.stderr) == (
        1,
        "line 2: ava t0: edf, prod_a: expected 8, got 9\n",
        "",
    )


@pytest.mark.parametrize(
    ("scenario", "message"),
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
def test_that_availability_command_with_invalid_scenario_returns_1(scenario: str, message: str) -> None:
    # Given
    expected_ending = f"{message}\n"

    # When
    result = run_command(scenario)

    # Then
    assert (result.returncode, result.stdout) == (1, "")
    assert result.stderr.endswith(expected_ending)
