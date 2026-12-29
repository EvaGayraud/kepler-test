from availability.infrastructure.dsl.model.scenario import Scenario
from availability.infrastructure.dsl.services.scenario_evaluation import ScenarioEvaluation
from availability.infrastructure.dsl.services.scenario_parsing import ScenarioParsing
from availability.setup.ioc.container_factory import ContainerFactory


def evaluate(scenario: str) -> list[str]:
    """Return an empty list if all ava lines match, otherwise human-readable failures."""
    with ContainerFactory().create() as container:
        scenario_parser: ScenarioParsing = container.get(ScenarioParsing)
        parsed_scenario = scenario_parser.parse(scenario)
        with container(context={Scenario: parsed_scenario}) as scenario_container:
            scenario_evaluator: ScenarioEvaluation = scenario_container.get(ScenarioEvaluation)
            return scenario_evaluator.evaluate(parsed_scenario)
