from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation
from availability.infrastructure.dsl.model.scenario import Scenario


class ScenarioBuilder:
    def __init__(self) -> None:
        self._capacities: dict[str, UnitCapacity] = {}
        self._messages: list[OutageMessage] = []
        self._expectations: list[AvailabilityExpectation] = []

    def has_capacity(self, unit: str) -> bool:
        return unit in self._capacities

    def add_capacity(self, capacity: UnitCapacity) -> None:
        self._capacities[capacity.unit] = capacity

    def add_message(self, message: OutageMessage) -> None:
        self._messages.append(message)

    def add_expectation(self, expectation: AvailabilityExpectation) -> None:
        self._expectations.append(expectation)

    def build(self) -> Scenario:
        return Scenario(
            capacities=tuple(self._capacities.values()),
            messages=tuple(self._messages),
            expectations=tuple(self._expectations),
        )
