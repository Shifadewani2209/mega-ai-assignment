from src.agents.orchestrator import OrchestratorAgent
from src.context import ContextBudget, ConversationTurn, SharedContext
from src.core.events import EventBus
from src.tools.registry import ToolRegistry


class AgentOrchestrator:
    """Compatibility facade around the production orchestrator agent."""

    def __init__(self, max_context_tokens: int = 4096) -> None:
        self.max_context_tokens = max_context_tokens

    async def execute(self, query: str) -> SharedContext:
        context = SharedContext(
            job_id="compat-job",
            conversation_state=[ConversationTurn(role="user", content=query)],
            context_budget=ContextBudget(total=self.max_context_tokens),
        )
        return await OrchestratorAgent(EventBus(), ToolRegistry()).execute(context)

