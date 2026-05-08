from src.context import ContextBudget, ContextBudgetManager, SharedContext


def test_budget_reservation_denies_overflow():
    context = SharedContext(job_id="test", context_budget=ContextBudget(total=10))
    manager = ContextBudgetManager(context)
    assert manager.reserve_tokens("agent", 11) is False
    assert context.policy_violations[0]["code"] == "budget_reservation_denied"

