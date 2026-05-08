from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.context import ContextBudget, ConversationTurn, SharedContext
from src.core.events import EventBus
from src.db.models import EvaluationCaseResult, EvaluationRun
from src.db.session import SessionLocal
from src.evaluation.cases import EVALUATION_CASES
from src.evaluation.scoring import score_case
from src.agents.orchestrator import OrchestratorAgent
from src.tools.registry import ToolRegistry


class EvaluationRunner:
    async def run_once(self, reason: str = "manual", only_failed: bool = False) -> EvaluationRun:
        async with SessionLocal() as session:
            cases = EVALUATION_CASES
            if only_failed:
                latest = (
                    await session.execute(
                        select(EvaluationRun).options(selectinload(EvaluationRun.cases)).order_by(EvaluationRun.created_at.desc()).limit(1)
                    )
                ).scalar_one_or_none()
                failed_ids = {case.case_id for case in latest.cases if case.failed} if latest else set()
                cases = [case for case in EVALUATION_CASES if case["id"] in failed_ids]
            run = EvaluationRun(reason=reason, summary={})
            session.add(run)
            await session.flush()
            failures = 0
            for case in cases:
                context = SharedContext(
                    job_id=f"eval-{run.id}-{case['id']}",
                    conversation_state=[ConversationTurn(role="user", content=case["prompt"])],
                    context_budget=ContextBudget(total=4096),
                )
                await OrchestratorAgent(EventBus(), ToolRegistry()).execute(context)
                output = context.agent_outputs.get("synthesis", "")
                trace = context.model_dump(mode="json")
                scores = score_case(case["prompt"], output, trace)
                failed = any(item["score"] < 0.6 for item in scores.values())
                failures += int(failed)
                session.add(EvaluationCaseResult(run_id=run.id, case_id=case["id"], prompt=case["prompt"], output=output, scores=scores, trace=trace, failed=failed))
            run.summary = {"case_count": len(cases), "failed_count": failures, "reproducible": True, "diff_key": run.id}
            await session.commit()
            await session.refresh(run)
            return run
