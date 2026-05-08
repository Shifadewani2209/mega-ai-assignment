from src.agents.base import Agent
from src.context import ExecutionHistoryItem, SharedContext


class DecompositionAgent(Agent):
    agent_id = "decomposition"
    default_budget = 500

    async def run(self, context: SharedContext) -> SharedContext:
        prompt = context.conversation_state[0].content
        subtasks = [
            {"id": "understand", "type": "analysis", "description": "Clarify intent and constraints", "depends_on": []},
            {"id": "retrieve", "type": "retrieval", "description": "Gather relevant supporting chunks", "depends_on": ["understand"]},
            {"id": "synthesize", "type": "synthesis", "description": "Produce answer with provenance", "depends_on": ["retrieve"]},
        ]
        if any(word in prompt.lower() for word in ["ambiguous", "unclear", "compare", "tradeoff"]):
            subtasks.insert(1, {"id": "disambiguate", "type": "analysis", "description": "Enumerate plausible interpretations", "depends_on": ["understand"]})
        context.subtasks = subtasks
        context.dependency_graph = {task["id"]: task["depends_on"] for task in subtasks}
        output = f"Created {len(subtasks)} typed subtasks with dependency gates: {context.dependency_graph}"
        context.execution_history.append(ExecutionHistoryItem(agent_id=self.agent_id, action="decompose", reasoning="Query requires staged planning before retrieval and synthesis."))
        context.add_agent_output(self.agent_id, output)
        await self.emit_token_stream(context, output)
        return context

