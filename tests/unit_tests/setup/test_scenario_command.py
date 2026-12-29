from pathlib import Path

import pytest

from availability.setup.scenario_command import ScenarioCommand


@pytest.mark.parametrize(
    ("scenario", "status", "output"),
    [
        pytest.param("cap: prod_a | 9\nava t0: edf, prod_a | 9", 0, "OK", id="match"),
        pytest.param("cap: prod_a | 9\nava t0: edf, prod_a | 8", 1, "expected 8, got 9", id="mismatch"),
        pytest.param("foo", 2, "error: line 1: cannot parse", id="malformed"),
        pytest.param("ava t0: edf, prod_a | 8", 2, "error: No capacity known for unit prod_a", id="unknown_unit"),
    ],
)
def test_that_scenario_command_run_with_file_successful(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], scenario: str, status: int, output: str
) -> None:
    path = tmp_path / "scenario.txt"
    path.write_text(scenario)

    assert ScenarioCommand().run([str(path)]) == status
    captured = capsys.readouterr()
    assert output in captured.out + captured.err


def test_that_scenario_command_run_with_missing_file_failed(tmp_path: Path) -> None:
    assert ScenarioCommand().run([str(tmp_path / "missing.txt")]) == 2
