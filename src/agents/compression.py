from src.agents.base import Agent
from src.context import SharedContext


class CompressionAgent(Agent):
    agent_id = "compression"
    default_budget = 300

    async def run(self, context: SharedContext) -> SharedContext:
        structured_turns = [turn for turn in context.conversation_state if turn.role in {"tool", "system"}]
        user_turns = [turn for turn in context.conversation_state if turn.role == "user"]
        compressed = "Compressed conversational filler while preserving structured tool outputs and latest user intent."
        context.conversation_state = user_turns[-2:] + structured_turns[-8:]
        context.add_agent_output(self.agent_id, compressed)
        await self.emit_token_stream(context, compressed)
        return context

