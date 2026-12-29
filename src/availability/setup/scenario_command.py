import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from availability.domain.availability.use_cases.reconstruct_availability.exceptions import (
    SlotCountMismatchException,
    UnknownUnitCapacityException,
)
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.setup.evaluate import evaluate


class ScenarioCommand:
    _SUCCESS = 0
    _MISMATCH = 1
    _INVALID = 2

    def run(self, arguments: Sequence[str] | None = None) -> int:
        return max(self._run_file(path) for path in self._parse(arguments))

    def _parse(self, arguments: Sequence[str] | None) -> list[Path]:
        parser = argparse.ArgumentParser(prog="availability", description="Check the ava lines of scenario files")
        parser.add_argument("files", nargs="+", type=Path, help="one scenario per file")
        files: list[Path] = parser.parse_args(arguments).files
        return files

    def _run_file(self, path: Path) -> int:
        try:
            failures = evaluate(path.read_text(encoding="utf-8"))
        except (OSError, InvalidScenarioException, SlotCountMismatchException, UnknownUnitCapacityException) as error:
            print(f"{path}: error: {error}", file=sys.stderr)
            return self._INVALID
        for failure in failures:
            print(f"{path}: {failure}")
        if failures:
            return self._MISMATCH
        print(f"{path}: OK")
        return self._SUCCESS
