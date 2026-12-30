from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_use_case import (
    ReconstructAvailabilityUseCase,
)
from availability.infrastructure.dsl.formatters.failure_formatter import format_failure
from availability.infrastructure.dsl.parsers.dsl_scenario_parser import parse_scenario
from availability.infrastructure.persistence.in_memory.in_memory_capacity_repository import InMemoryCapacityRepository
from availability.infrastructure.persistence.in_memory.in_memory_outage_message_repository import (
    InMemoryOutageMessageRepository,
)


def evaluate(scenario: str) -> list[str]:
    """Return an empty list if all ava lines match, otherwise human-readable failures."""
    parsed_scenario = parse_scenario(scenario)

    reconstruct_availability_use_case = ReconstructAvailabilityUseCase(
        capacity_repository=InMemoryCapacityRepository(parsed_scenario.capacities),
        outage_message_repository=InMemoryOutageMessageRepository(parsed_scenario.messages),
    )

    failures: list[str] = []
    for expectation in parsed_scenario.expectations:
        response = reconstruct_availability_use_case.execute(expectation.request)
        if response.availability_by_slot != expectation.expected_by_slot:
            failures.append(format_failure(expectation, response.availability_by_slot))
    return failures
