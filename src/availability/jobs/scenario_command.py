import argparse
import sys
from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.exceptions import (
    SlotCountMismatchException,
    UnknownUnitCapacityException,
)
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.jobs.evaluate import evaluate


class ScenarioCommand:
    _SUCCESS = 0
    _MISMATCH = 1
    _INVALID = 2

    def run(self, arguments: Sequence[str] | None = None) -> int:
        try:
            failures = evaluate(self._parse_scenario(arguments))
        except (InvalidScenarioException, SlotCountMismatchException, UnknownUnitCapacityException) as error:
            print(f"error: {error}", file=sys.stderr)
            return self._INVALID
        if failures:
            print("\n".join(failures))
            return self._MISMATCH
        print("OK")
        return self._SUCCESS

    def _parse_scenario(self, arguments: Sequence[str] | None) -> str:
        parser = argparse.ArgumentParser(prog="availability", description="Check the ava lines of a scenario")
        parser.add_argument("scenario", help="the text of the scenario")
        scenario: str = parser.parse_args(arguments).scenario
        return scenario
