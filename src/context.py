from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

from src.core.tokenizer import estimate_tokens


class ConversationTurn(BaseModel):
    role: Literal["user", "agent", "tool", "system"]
    content: str
    agent_id: str | None = None
    created_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())


class Citation(BaseModel):
    chunk_id: str
    url: str
    title: str
    used_for: str


class ProvenanceSpan(BaseModel):
    sentence: str
    source_agent: str
    source_chunk: str | None = None
    confidence: float = 0.0


class ExecutionHistoryItem(BaseModel):
    agent_id: str
    action: str
    reasoning: str
    timestamp: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())


class ContextBudget(BaseModel):
    total: int
    reserved: dict[str, int] = Field(default_factory=dict)
    used: dict[str, int] = Field(default_factory=dict)


class SharedContext(BaseModel):
    job_id: str
    conversation_state: list[ConversationTurn] = Field(default_factory=list)
    tool_outputs: dict[str, Any] = Field(default_factory=dict)
    citations: list[Citation] = Field(default_factory=list)
    critique_scores: dict[str, Any] = Field(default_factory=dict)
    token_usage: dict[str, int] = Field(default_factory=dict)
    context_budget: ContextBudget
    provenance_data: list[ProvenanceSpan] = Field(default_factory=list)
    execution_history: list[ExecutionHistoryItem] = Field(default_factory=list)
    policy_violations: list[dict[str, Any]] = Field(default_factory=list)
    agent_outputs: dict[str, str] = Field(default_factory=dict)
    subtasks: list[dict[str, Any]] = Field(default_factory=list)
    dependency_graph: dict[str, list[str]] = Field(default_factory=dict)

    def add_agent_output(self, agent_id: str, output: str) -> None:
        self.agent_outputs[agent_id] = output
        self.conversation_state.append(ConversationTurn(role="agent", agent_id=agent_id, content=output))
        self.token_usage[agent_id] = self.token_usage.get(agent_id, 0) + estimate_tokens(output)


class ContextBudgetManager:
    def __init__(self, context: SharedContext) -> None:
        self.context = context

    def remaining_budget(self) -> int:
        used = sum(self.context.context_budget.used.values()) + sum(self.context.token_usage.values())
        reserved = sum(self.context.context_budget.reserved.values())
        return self.context.context_budget.total - used - reserved

    def reserve_tokens(self, agent_id: str, amount: int) -> bool:
        if amount > self.remaining_budget():
            self.context.policy_violations.append({"agent_id": agent_id, "code": "budget_reservation_denied", "requested": amount})
            return False
        self.context.context_budget.reserved[agent_id] = amount
        return True

    def enforce_policy(self, agent_id: str) -> bool:
        used = self.context.token_usage.get(agent_id, 0)
        reserved = self.context.context_budget.reserved.get(agent_id, 0)
        if used > reserved:
            self.context.policy_violations.append({"agent_id": agent_id, "code": "context_budget_exceeded", "used": used, "reserved": reserved})
            return False
        self.context.context_budget.used[agent_id] = used
        return True

