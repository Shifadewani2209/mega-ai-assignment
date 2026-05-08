from src.agents.base import Agent
from src.context import Citation, ProvenanceSpan, SharedContext
from src.tools.registry import ToolRegistry


class RetrievalAgent(Agent):
    agent_id = "retrieval"
    default_budget = 700

    def __init__(self, event_bus, tools: ToolRegistry) -> None:
        super().__init__(event_bus)
        self.tools = tools

    async def run(self, context: SharedContext) -> SharedContext:
        prompt = context.conversation_state[0].content
        await self.event_bus.publish("tool_started", job_id=context.job_id, agent_id=self.agent_id, tool_name="web_search_stub")
        result = await self.tools.get("web_search_stub").run({"query": prompt}, job_id=context.job_id, agent_id=self.agent_id, accepted=True)
        context.tool_outputs["web_search_stub"] = result.model_dump()
        chunks = result.output.get("results", [])[:2]
        for chunk in chunks:
            context.citations.append(Citation(chunk_id=chunk["chunk_id"], url=chunk["url"], title=chunk["title"], used_for="multi-hop support"))
        answer = "Multi-hop retrieval used chunk_foundations for orchestration shape and chunk_controls for production controls."
        context.provenance_data.extend(
            [
                ProvenanceSpan(sentence="Planning, retrieval, critique, and synthesis should be separate responsibilities.", source_agent=self.agent_id, source_chunk="chunk_foundations", confidence=0.86),
                ProvenanceSpan(sentence="Context budgets, retries, and traces are production controls.", source_agent=self.agent_id, source_chunk="chunk_controls", confidence=0.88),
            ]
        )
        context.add_agent_output(self.agent_id, answer)
        await self.emit_token_stream(context, answer)
        await self.event_bus.publish("tool_completed", job_id=context.job_id, agent_id=self.agent_id, tool_name="web_search_stub", status=result.status, retries=result.retries)
        return context

