from unittest.mock import Mock

import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_response import (
    ReconstructAvailabilityResponse,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.reconstructing_availability_use_case import (
    ReconstructingAvailabilityUseCase,
)
from availability.infrastructure.dsl.evaluators.scenario_evaluator import ScenarioEvaluator
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation
from availability.infrastructure.dsl.model.scenario import Scenario
from availability.infrastructure.dsl.services.failure_formatting import FailureFormatting

EXPECTATION = AvailabilityExpectation(
    line_number=4,
    request=ReconstructAvailabilityRequest(provider="edf", unit="prod_a", known_at=2),
    expected_by_slot=(9, None),
)


@pytest.mark.parametrize(("actual_by_slot", "failures"), [((9, None), []), ((8, None), ["failure"])])
def test_that_scenario_evaluator_evaluate_with_expectation_successful(
    actual_by_slot: SlotValues, failures: list[str]
) -> None:
    use_case = Mock(spec=ReconstructingAvailabilityUseCase)
    use_case.execute.return_value = ReconstructAvailabilityResponse(availability_by_slot=actual_by_slot)
    failure_formatter = Mock(spec=FailureFormatting)
    failure_formatter.format.return_value = "failure"
    sut = ScenarioEvaluator(use_case, failure_formatter)

    assert sut.evaluate(Scenario(capacities=(), messages=(), expectations=(EXPECTATION,))) == failures
    use_case.execute.assert_called_once_with(EXPECTATION.request)
