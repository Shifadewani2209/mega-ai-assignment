from src.evaluation.cases import EVALUATION_CASES
from src.evaluation.runner import EvaluationRunner


class EvaluationHarness:
    def __init__(self, orchestrator=None) -> None:
        self.orchestrator = orchestrator
        self.test_cases = [{"id": case["id"], "type": case["category"], "prompt": case["prompt"]} for case in EVALUATION_CASES]

    async def run_evaluation(self, db=None) -> str:
        run = await EvaluationRunner().run_once(reason="compat_harness")
        return run.id

