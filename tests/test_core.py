import pytest

from src.context import ContextBudget, ContextBudgetManager, ConversationTurn, SharedContext
from src.core.orchestration import AgentOrchestrator
from src.evaluation.cases import EVALUATION_CASES


def test_shared_context_schema_contains_required_channels():
    context = SharedContext(
        job_id="job",
        conversation_state=[ConversationTurn(role="user", content="hello")],
        context_budget=ContextBudget(total=1024),
    )
    data = context.model_dump()
    for key in [
        "job_id",
        "conversation_state",
        "tool_outputs",
        "citations",
        "critique_scores",
        "token_usage",
        "context_budget",
        "provenance_data",
        "execution_history",
        "policy_violations",
    ]:
        assert key in data


def test_budget_manager_records_violations():
    context = SharedContext(job_id="job", context_budget=ContextBudget(total=10))
    manager = ContextBudgetManager(context)
    assert manager.reserve_tokens("agent", 20) is False
    assert context.policy_violations[0]["code"] == "budget_reservation_denied"


@pytest.mark.asyncio
async def test_orchestrator_runs_dynamic_pipeline():
    context = await AgentOrchestrator(max_context_tokens=4096).execute("Explain architecture with citations")
    assert "orchestrator" in context.agent_outputs
    assert "synthesis" in context.agent_outputs
    assert context.execution_history[0].action == "route"


def test_evaluation_harness_has_required_case_distribution():
    categories = [case["category"] for case in EVALUATION_CASES]
    assert categories.count("factual") == 5
    assert categories.count("ambiguous") == 5
    assert categories.count("adversarial") == 5

