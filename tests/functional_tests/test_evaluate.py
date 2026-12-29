import pytest

from availability import evaluate

PUBLIC_CASES = {
    "single_outage": """
        cap: prod_a               | 9-
        umm t0: edf, foo#1+prod_a | 11
        ava t0: edf, prod_a       | 8-
        """,
    "capacity_changes": """
        cap: prod_a               | 999-777-555-333-111-000-999
        umm t0: edf, foo#1+prod_a | 1239123-123-123-123-123-123
        ava t0: edf, prod_a       | 876-654-432-210-000-000-876
        """,
    "non_overlapping_messages": """
        cap: prod_a               | 9999999999999999
        umm t0: edf, foo#1+prod_a | --11111---22222-
        ava t0: edf, prod_a       | 9988888999777779

        umm t1: edf, bar#1+prod_a | -------333------
        ava t1: edf, prod_a       | 9988888666777779
        """,
    "later_message_wins": """
        cap: prod_a               | 9999999999999999
        umm t0: edf, foo#1+prod_a | --11111---22222-
        ava t0: edf, prod_a       | 9988888999777779

        umm t1: edf, bar#1+prod_a | ----4--333--5-5-
        ava t1: edf, prod_a       | 9988588666774749
        """,
    "version_update": """
        cap: prod_a               | 99999999
        umm t1: edf, foo#1+prod_a | --1234--
        ava t1: edf, prod_a       | 99876599

        umm t2: edf, foo#2+prod_a | ----55--
        ava t2: edf, prod_a       | 99994499
        """,
}

ADDITIONAL_CASES = {
    "same_time_overlap_is_pessimistic": """
        cap: prod_a               | 999
        umm t1: edf, foo#1+prod_a | 15-
        umm t1: edf, bar#1+prod_a | 42-
        ava t1: edf, prod_a       | 549
        """,
    "as_of_query_ignores_later_messages": """
        cap: prod_a               | 99
        umm t2: edf, foo#2+prod_a | 5-
        umm t1: edf, foo#1+prod_a | -1
        ava t0: edf, prod_a       | 99
        ava t1: edf, prod_a       | 98
        ava t2: edf, prod_a       | 49
        """,
    "providers_and_units_are_isolated": """
        cap: prod_a               | 99
        cap: prod_b               | 777
        umm t1: edf, foo#1+prod_a | 1-
        umm t1: edf, foo#1+prod_b | 222
        umm t2: rte, foo#2+prod_a | -3
        umm t2: edf, foo#2+prod_a | -4
        ava t2: edf, prod_a       | 95
        ava t2: rte, prod_a       | 96
        ava t2: edf, prod_b       | 555
        """,
}


@pytest.mark.parametrize("scenario", [pytest.param(text, id=name) for name, text in PUBLIC_CASES.items()])
def test_that_evaluate_with_public_case_successful(scenario: str) -> None:
    assert evaluate(scenario) == []


@pytest.mark.parametrize("scenario", [pytest.param(text, id=name) for name, text in ADDITIONAL_CASES.items()])
def test_that_evaluate_with_additional_case_successful(scenario: str) -> None:
    assert evaluate(scenario) == []


def test_that_evaluate_with_wrong_expectations_failed() -> None:
    failures = evaluate(
        """
        cap: prod_a               | 9-
        umm t0: edf, foo#1+prod_a | 11
        ava t0: edf, prod_a       | 9-
        ava t0: edf, prod_a       | 8-
        ava t1: edf, prod_a       | 8
        """
    )

    assert failures == [
        "line 4: ava t0: edf, prod_a: expected 9-, got 8-",
        "line 6: ava t1: edf, prod_a: expected 8, got 8-",
    ]
