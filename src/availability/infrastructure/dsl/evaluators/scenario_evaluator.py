from availability.domain.availability.use_cases.reconstruct_availability.services.reconstructing_availability_use_case import (
    ReconstructingAvailabilityUseCase,
)
from availability.infrastructure.dsl.model.scenario import Scenario
from availability.infrastructure.dsl.services.failure_formatting import FailureFormatting
from availability.infrastructure.dsl.services.scenario_evaluation import ScenarioEvaluation


class ScenarioEvaluator(ScenarioEvaluation):
    def __init__(
        self,
        reconstruct_availability_use_case: ReconstructingAvailabilityUseCase,
        failure_formatter: FailureFormatting,
    ) -> None:
        self._reconstruct_availability_use_case = reconstruct_availability_use_case
        self._failure_formatter = failure_formatter

    def evaluate(self, scenario: Scenario) -> list[str]:
        failures: list[str] = []
        for expectation in scenario.expectations:
            response = self._reconstruct_availability_use_case.execute(expectation.request)
            if response.availability_by_slot != expectation.expected_by_slot:
                failures.append(self._failure_formatter.format(expectation, response.availability_by_slot))
        return failures
