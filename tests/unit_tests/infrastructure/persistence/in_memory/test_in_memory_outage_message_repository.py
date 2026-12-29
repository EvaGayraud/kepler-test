from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.in_memory_outage_message_repository import (
    InMemoryOutageMessageRepository,
)


def message(provider: str, unit: str, published_at: int) -> OutageMessage:
    return OutageMessage(
        provider=provider,
        unit=unit,
        message_id="foo",
        version=1,
        published_at=published_at,
        unavailable_by_slot=(1,),
    )


def test_that_in_memory_outage_message_repository_list_published_until_with_mixed_messages_successful() -> None:
    before, at_limit = message("edf", "prod_a", 1), message("edf", "prod_a", 2)
    sut = InMemoryOutageMessageRepository(
        [before, at_limit, message("edf", "prod_a", 3), message("rte", "prod_a", 1), message("edf", "prod_b", 1)]
    )

    assert sut.list_published_until("edf", "prod_a", as_of=2) == [before, at_limit]


def test_that_in_memory_outage_message_repository_list_published_until_without_message_successful() -> None:
    assert InMemoryOutageMessageRepository([]).list_published_until("edf", "prod_a", as_of=2) == []
