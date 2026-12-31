from availability import evaluate


def test_that_evaluate_with_single_outage_successful() -> None:
    # Given
    scenario = """
        cap: prod_a               | 9-
        umm t0: edf, foo#1+prod_a | 11
        ava t0: edf, prod_a       | 8-
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == []


def test_that_evaluate_with_capacity_changes_successful() -> None:
    # Given
    scenario = """
        cap: prod_a               | 999-777-555-333-111-000-999
        umm t0: edf, foo#1+prod_a | 1239123-123-123-123-123-123
        ava t0: edf, prod_a       | 876-654-432-210-000-000-876
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == []


def test_that_evaluate_with_non_overlapping_messages_successful() -> None:
    # Given
    scenario = """
        cap: prod_a               | 9999999999999999
        umm t0: edf, foo#1+prod_a | --11111---22222-
        ava t0: edf, prod_a       | 9988888999777779

        umm t1: edf, bar#1+prod_a | -------333------
        ava t1: edf, prod_a       | 9988888666777779
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == []


def test_that_evaluate_with_later_message_on_overlap_successful() -> None:
    # Given
    scenario = """
        cap: prod_a               | 9999999999999999
        umm t0: edf, foo#1+prod_a | --11111---22222-
        ava t0: edf, prod_a       | 9988888999777779

        umm t1: edf, bar#1+prod_a | ----4--333--5-5-
        ava t1: edf, prod_a       | 9988588666774749
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == []


def test_that_evaluate_with_version_update_successful() -> None:
    # Given
    scenario = """
        cap: prod_a               | 99999999
        umm t1: edf, foo#1+prod_a | --1234--
        ava t1: edf, prod_a       | 99876599

        umm t2: edf, foo#2+prod_a | ----55--
        ava t2: edf, prod_a       | 99994499
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == []


def test_that_evaluate_with_messages_published_after_query_successful() -> None:
    # Given
    scenario = """
        cap: prod_a               | 99
        umm t2: edf, foo#2+prod_a | 5-
        umm t1: edf, foo#1+prod_a | -1
        ava t0: edf, prod_a       | 99
        ava t1: edf, prod_a       | 98
        ava t2: edf, prod_a       | 49
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == []


def test_that_evaluate_with_several_providers_and_units_successful() -> None:
    # Given
    scenario = """
        cap: prod_a               | 99
        cap: prod_b               | 777
        umm t1: edf, foo#1+prod_a | 1-
        umm t1: edf, foo#1+prod_b | 222
        umm t2: rte, foo#2+prod_a | -3
        umm t2: edf, foo#2+prod_a | -4
        ava t2: edf, prod_a       | 95
        ava t2: rte, prod_a       | 96
        ava t2: edf, prod_b       | 555
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == []


def test_that_evaluate_with_wrong_expected_value_failed() -> None:
    # Given
    scenario = """
        cap: prod_a               | 9-
        umm t0: edf, foo#1+prod_a | 11
        ava t0: edf, prod_a       | 9-
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == ["line 3: ava t0: edf, prod_a: expected 9-, computed 8-"]


def test_that_evaluate_with_missing_expected_slot_failed() -> None:
    # Given
    scenario = """
        cap: prod_a               | 9-
        umm t0: edf, foo#1+prod_a | 11
        ava t0: edf, prod_a       | 8
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == ["line 3: ava t0: edf, prod_a: expected 8, computed 8-"]


def test_that_evaluate_with_several_wrong_expected_values_failed() -> None:
    # Given
    scenario = """
        cap: prod_a               | 9-
        umm t1: edf, foo#1+prod_a | 11
        ava t0: edf, prod_a       | 8-
        ava t1: edf, prod_a       | 8-
        ava t2: edf, prod_a       | 9-
        """

    # When
    failures = evaluate(scenario)

    # Then
    assert failures == [
        "line 3: ava t0: edf, prod_a: expected 8-, computed 9-",
        "line 5: ava t2: edf, prod_a: expected 9-, computed 8-",
    ]
