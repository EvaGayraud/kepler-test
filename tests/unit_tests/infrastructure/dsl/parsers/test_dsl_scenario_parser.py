from unittest.mock import Mock

import pytest

from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.scenario import Scenario
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.dsl_scenario_parser import DslScenarioParser
from availability.infrastructure.dsl.services.scenario_line_parsing import ScenarioLineParsing


def test_that_dsl_scenario_parser_parse_with_supported_line_successful() -> None:
    unsupported, supported = Mock(spec=ScenarioLineParsing), Mock(spec=ScenarioLineParsing)
    unsupported.is_supported_by.return_value = False
    supported.is_supported_by.return_value = True

    DslScenarioParser([unsupported, supported]).parse("\n  first  \n\nsecond")

    unsupported.parse.assert_not_called()
    assert [call.args[0] for call in supported.parse.call_args_list] == [
        ScenarioLine(number=2, text="first"),
        ScenarioLine(number=4, text="second"),
    ]


def test_that_dsl_scenario_parser_parse_without_line_successful() -> None:
    assert DslScenarioParser([]).parse("\n  \n") == Scenario(capacities={}, messages=(), expectations=())


def test_that_dsl_scenario_parser_parse_with_unsupported_line_failed() -> None:
    with pytest.raises(InvalidScenarioException, match="line 2: cannot parse 'foo'"):
        DslScenarioParser([]).parse("\nfoo")
