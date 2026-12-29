from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_use_case import (
    ReconstructAvailabilityUseCase,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.reconstructing_availability_use_case import (
    ReconstructingAvailabilityUseCase,
)
from availability.infrastructure.dsl.scenario_parser import parse_scenario
from availability.infrastructure.dsl.slot_values_codec import encode_slot_values
from availability.infrastructure.persistence.in_memory.in_memory_capacity_repository import InMemoryCapacityRepository
from availability.infrastructure.persistence.in_memory.in_memory_outage_message_repository import (
    InMemoryOutageMessageRepository,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_provider_specification import (
    InMemoryOutageMessageProviderSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_published_until_specification import (
    InMemoryOutageMessagePublishedUntilSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_specification_composite import (
    InMemoryOutageMessageSpecificationComposite,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_unit_specification import (
    InMemoryOutageMessageUnitSpecification,
)


def evaluate(scenario: str) -> list[str]:
    """Return an empty list if all ava lines match, otherwise human-readable failures."""
    parsed = parse_scenario(scenario)
    use_case: ReconstructingAvailabilityUseCase = ReconstructAvailabilityUseCase(
        capacity_repository=InMemoryCapacityRepository(parsed.capacities),
        outage_message_repository=InMemoryOutageMessageRepository(
            messages=parsed.messages,
            specification_composition=InMemoryOutageMessageSpecificationComposite(
                [
                    InMemoryOutageMessageProviderSpecification(),
                    InMemoryOutageMessageUnitSpecification(),
                    InMemoryOutageMessagePublishedUntilSpecification(),
                ]
            ),
        ),
    )

    failures: list[str] = []
    for expectation in parsed.expectations:
        request = expectation.request
        actual_by_slot = use_case.execute(request).availability_by_slot
        if actual_by_slot != expectation.expected_by_slot:
            failures.append(
                f"line {expectation.line_number}: ava t{request.as_of}: {request.provider}, {request.unit}: "
                f"expected {encode_slot_values(expectation.expected_by_slot)}, "
                f"got {encode_slot_values(actual_by_slot)}"
            )
    return failures
