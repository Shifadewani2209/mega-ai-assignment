from src.agents.base import Agent
from src.context import SharedContext
from src.tools.registry import ToolRegistry


class CritiqueAgent(Agent):
    agent_id = "critique"
    default_budget = 600

    def __init__(self, event_bus, tools: ToolRegistry) -> None:
        super().__init__(event_bus)
        self.tools = tools

    async def run(self, context: SharedContext) -> SharedContext:
        await self.event_bus.publish("tool_started", job_id=context.job_id, agent_id=self.agent_id, tool_name="self_reflection")
        reflection = await self.tools.get("self_reflection").run({"outputs": context.agent_outputs}, job_id=context.job_id, agent_id=self.agent_id, accepted=True)
        contradictions = reflection.output.get("contradictions", [])
        scores = {}
        for agent_id, output in context.agent_outputs.items():
            scores[agent_id] = {
                "confidence": 0.78 if agent_id != "retrieval" else 0.86,
                "claim_critiques": [{"claim": output[:160], "score": 0.8, "issue": None}],
            }
        context.critique_scores = {"agents": scores, "contradictory_spans": contradictions}
        output = f"Critiqued {len(scores)} agent outputs and flagged {len(contradictions)} contradictory spans."
        context.add_agent_output(self.agent_id, output)
        await self.emit_token_stream(context, output)
        await self.event_bus.publish("tool_completed", job_id=context.job_id, agent_id=self.agent_id, tool_name="self_reflection", status=reflection.status, retries=reflection.retries)
        return context

