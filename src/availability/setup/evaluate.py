from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_use_case import (
    ReconstructAvailabilityUseCase,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.latest_publication_unavailability_resolver import (
    LatestPublicationUnavailabilityResolver,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.latest_version_message_selector import (
    LatestVersionMessageSelector,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.slot_count_validator import (
    SlotCountValidator,
)
from availability.infrastructure.dsl.codecs.digit_slot_values_codec import DigitSlotValuesCodec
from availability.infrastructure.dsl.evaluators.scenario_evaluator import ScenarioEvaluator
from availability.infrastructure.dsl.evaluators.text_failure_formatter import TextFailureFormatter
from availability.infrastructure.dsl.parsers.availability_line_parser import AvailabilityLineParser
from availability.infrastructure.dsl.parsers.capacity_line_parser import CapacityLineParser
from availability.infrastructure.dsl.parsers.dsl_scenario_parser import DslScenarioParser
from availability.infrastructure.dsl.parsers.outage_message_line_parser import OutageMessageLineParser
from availability.infrastructure.persistence.in_memory.in_memory_capacity_repository import InMemoryCapacityRepository
from availability.infrastructure.persistence.in_memory.in_memory_outage_message_repository import (
    InMemoryOutageMessageRepository,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_max_published_at_specification import (
    InMemoryOutageMessageMaxPublishedAtSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_provider_specification import (
    InMemoryOutageMessageProviderSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_specification_composite import (
    InMemoryOutageMessageSpecificationComposite,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_unit_specification import (
    InMemoryOutageMessageUnitSpecification,
)


def evaluate(scenario: str) -> list[str]:
    """Return an empty list if all ava lines match, otherwise human-readable failures."""
    slot_values_codec = DigitSlotValuesCodec()
    scenario_parser = DslScenarioParser(
        [
            CapacityLineParser(slot_values_codec),
            OutageMessageLineParser(slot_values_codec),
            AvailabilityLineParser(slot_values_codec),
        ]
    )
    parsed_scenario = scenario_parser.parse(scenario)

    specification_composite = InMemoryOutageMessageSpecificationComposite(
        [
            InMemoryOutageMessageProviderSpecification(),
            InMemoryOutageMessageUnitSpecification(),
            InMemoryOutageMessageMaxPublishedAtSpecification(),
        ]
    )
    reconstruct_availability_use_case = ReconstructAvailabilityUseCase(
        capacity_repository=InMemoryCapacityRepository(parsed_scenario.capacities),
        outage_message_repository=InMemoryOutageMessageRepository(parsed_scenario.messages, specification_composite),
        active_message_selector=LatestVersionMessageSelector(),
        slot_count_validator=SlotCountValidator(),
        unavailability_resolver=LatestPublicationUnavailabilityResolver(),
    )
    scenario_evaluator = ScenarioEvaluator(reconstruct_availability_use_case, TextFailureFormatter(slot_values_codec))

    return scenario_evaluator.evaluate(parsed_scenario)
