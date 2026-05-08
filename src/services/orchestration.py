import json
from uuid import uuid4

from src.agents.orchestrator import OrchestratorAgent
from src.context import ContextBudget, ConversationTurn, SharedContext
from src.core.events import EventBus
from src.db.models import Job, ToolCall
from src.db.session import SessionLocal
from src.services.trace import TraceRecorder
from src.tools.registry import ToolRegistry


class OrchestrationService:
    def __init__(self) -> None:
        self.tools = ToolRegistry()

    async def run_stream(self, query: str, context_budget: int):
        job_id = str(uuid4())
        event_bus = EventBus()
        context = SharedContext(
            job_id=job_id,
            conversation_state=[ConversationTurn(role="user", content=query)],
            context_budget=ContextBudget(total=context_budget),
        )
        async with SessionLocal() as session:
            job = Job(id=job_id, prompt=query, status="running", context=context.model_dump(mode="json"))
            session.add(job)
            await session.commit()

        async def execute() -> None:
            nonlocal context
            orchestrator = OrchestratorAgent(event_bus, self.tools)
            context = await orchestrator.execute(context)
            async with SessionLocal() as session:
                job = await session.get(Job, job_id)
                if job is not None:
                    job.status = "completed"
                    job.final_answer = context.agent_outputs.get("synthesis", "")
                    job.context = context.model_dump(mode="json")
                    for tool_name, tool_result in context.tool_outputs.items():
                        session.add(
                            ToolCall(
                                job_id=job_id,
                                agent_id="retrieval" if tool_name == "web_search_stub" else "unknown",
                                tool_name=tool_name,
                                status=tool_result.get("status", "execution_error"),
                                latency_ms=tool_result.get("latency_ms", 0.0),
                                retries=tool_result.get("retries", 0),
                                input={},
                                output=tool_result.get("output", {}),
                            )
                        )
                    await session.commit()
                    final_answer = job.final_answer
                else:
                    final_answer = context.agent_outputs.get("synthesis", "")
            await event_bus.publish("completed", job_id=job_id, final_answer=final_answer)

        import asyncio

        task = asyncio.create_task(execute())
        yield {"event": "job_started", "data": json.dumps({"job_id": job_id})}
        async for event in event_bus.stream():
            async with SessionLocal() as session:
                await TraceRecorder(session).record(job_id, event.type, event.payload, event.payload.get("agent_id"))
                await session.commit()
            yield {"event": event.type, "data": json.dumps(event.payload)}
            if event.type == "completed":
                break
        await task
