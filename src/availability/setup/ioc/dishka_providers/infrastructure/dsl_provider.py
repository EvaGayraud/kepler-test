from dishka import Provider, Scope, from_context, provide

from availability.infrastructure.dsl.codecs.digit_slot_values_codec import DigitSlotValuesCodec
from availability.infrastructure.dsl.evaluators.scenario_evaluator import ScenarioEvaluator
from availability.infrastructure.dsl.evaluators.text_failure_formatter import TextFailureFormatter
from availability.infrastructure.dsl.model.scenario import Scenario
from availability.infrastructure.dsl.parsers.availability_line_parser import AvailabilityLineParser
from availability.infrastructure.dsl.parsers.capacity_line_parser import CapacityLineParser
from availability.infrastructure.dsl.parsers.dsl_scenario_parser import DslScenarioParser
from availability.infrastructure.dsl.parsers.outage_message_line_parser import OutageMessageLineParser
from availability.infrastructure.dsl.services.failure_formatting import FailureFormatting
from availability.infrastructure.dsl.services.scenario_evaluation import ScenarioEvaluation
from availability.infrastructure.dsl.services.scenario_parsing import ScenarioParsing
from availability.infrastructure.dsl.services.slot_values_coding import SlotValuesCoding


class DslProvider(Provider):
    scenario = from_context(Scenario, scope=Scope.REQUEST)
    slot_values_codec = provide(DigitSlotValuesCodec, provides=SlotValuesCoding, scope=Scope.APP)
    failure_formatter = provide(TextFailureFormatter, provides=FailureFormatting, scope=Scope.APP)
    scenario_evaluator = provide(ScenarioEvaluator, provides=ScenarioEvaluation, scope=Scope.REQUEST)

    @provide(scope=Scope.APP)
    def scenario_parser(self, slot_values_codec: SlotValuesCoding) -> ScenarioParsing:
        return DslScenarioParser(
            [
                CapacityLineParser(slot_values_codec),
                OutageMessageLineParser(slot_values_codec),
                AvailabilityLineParser(slot_values_codec),
            ]
        )
