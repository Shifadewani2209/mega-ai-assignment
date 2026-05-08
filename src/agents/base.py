import time
from abc import ABC, abstractmethod

from src.context import ContextBudgetManager, SharedContext
from src.core.events import EventBus
from src.core.logging import get_logger, stable_hash

logger = get_logger(__name__)


class Agent(ABC):
    agent_id: str
    default_budget: int

    def __init__(self, event_bus: EventBus) -> None:
        self.event_bus = event_bus

    @abstractmethod
    async def run(self, context: SharedContext) -> SharedContext:
        raise NotImplementedError

    async def emit_token_stream(self, context: SharedContext, text: str) -> None:
        for token in text.split():
            await self.event_bus.publish("token", job_id=context.job_id, agent_id=self.agent_id, token=token + " ")

    async def execute(self, context: SharedContext) -> SharedContext:
        manager = ContextBudgetManager(context)
        manager.reserve_tokens(self.agent_id, self.default_budget)
        started = time.perf_counter()
        await self.event_bus.publish("agent_started", job_id=context.job_id, agent_id=self.agent_id, remaining_budget=manager.remaining_budget())
        before = context.model_dump()
        context = await self.run(context)
        manager.enforce_policy(self.agent_id)
        output = context.agent_outputs.get(self.agent_id, "")
        latency = (time.perf_counter() - started) * 1000
        logger.info(
            "agent_completed",
            extra={
                "event_type": "agent_completed",
                "job_id": context.job_id,
                "agent_id": self.agent_id,
                "latency": latency,
                "token_count": context.token_usage.get(self.agent_id, 0),
                "input_hash": stable_hash(before),
                "output_hash": stable_hash(output),
                "policy_violations": context.policy_violations,
            },
        )
        await self.event_bus.publish("agent_completed", job_id=context.job_id, agent_id=self.agent_id, remaining_budget=manager.remaining_budget())
        return context

