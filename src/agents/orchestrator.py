from src.agents.base import Agent
from src.agents.compression import CompressionAgent
from src.agents.critique import CritiqueAgent
from src.agents.decomposition import DecompositionAgent
from src.agents.retrieval import RetrievalAgent
from src.agents.synthesis import SynthesisAgent
from src.context import ContextBudgetManager, ExecutionHistoryItem, SharedContext
from src.tools.registry import ToolRegistry


class OrchestratorAgent(Agent):
    agent_id = "orchestrator"
    default_budget = 500

    def __init__(self, event_bus, tools: ToolRegistry) -> None:
        super().__init__(event_bus)
        self.tools = tools

    def plan(self, context: SharedContext) -> list[Agent]:
        prompt = context.conversation_state[0].content.lower()
        agents: list[Agent] = [DecompositionAgent(self.event_bus)]
        if any(term in prompt for term in ["source", "cite", "latest", "search", "explain", "architecture", "prompt injection"]):
            agents.append(RetrievalAgent(self.event_bus, self.tools))
        if ContextBudgetManager(context).remaining_budget() < 1200:
            agents.append(CompressionAgent(self.event_bus))
        agents.extend([CritiqueAgent(self.event_bus, self.tools), SynthesisAgent(self.event_bus)])
        return agents

    async def run(self, context: SharedContext) -> SharedContext:
        agents = self.plan(context)
        reasoning = "Selected agents dynamically from query semantics, current context budget, and need for critique before synthesis."
        context.execution_history.append(ExecutionHistoryItem(agent_id=self.agent_id, action="route", reasoning=reasoning))
        context.add_agent_output(self.agent_id, f"Routing decision: {[agent.agent_id for agent in agents]}. Reasoning: {reasoning}")
        await self.event_bus.publish("routing_decision", job_id=context.job_id, agent_id=self.agent_id, agents=[agent.agent_id for agent in agents], reasoning=reasoning)
        for agent in agents:
            context = await agent.execute(context)
        return context

