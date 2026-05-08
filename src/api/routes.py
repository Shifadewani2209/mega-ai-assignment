from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sse_starlette.sse import EventSourceResponse
from fastapi import APIRouter, Depends

from src.agents.meta_prompt import MetaPromptImprovementAgent
from src.context import ContextBudget, ConversationTurn, SharedContext
from src.core.errors import AppError
from src.core.events import EventBus
from src.db.models import EvaluationRun, Job, PromptReview
from src.db.session import get_session
from src.evaluation.runner import EvaluationRunner
from src.schemas import EvalLatestResponse, PromptReviewRequest, PromptReviewResponse, QueryRequest, RerunFailedResponse, TraceResponse
from src.services.orchestration import OrchestrationService
from src.services.trace import TraceRecorder

router = APIRouter()


@router.post("/query/stream")
async def query_stream(payload: QueryRequest, session: AsyncSession = Depends(get_session)):
    service = OrchestrationService()
    return EventSourceResponse(service.run_stream(payload.query, payload.context_budget))


@router.get("/trace/{job_id}", response_model=TraceResponse)
async def get_trace(job_id: str, session: AsyncSession = Depends(get_session)):
    job = await session.get(Job, job_id)
    if not job:
        raise AppError("job_not_found", f"Job {job_id} was not found", 404)
    events = await TraceRecorder(session).list_events(job_id)
    return TraceResponse(
        job_id=job.id,
        status=job.status,
        final_answer=job.final_answer,
        context=job.context,
        events=[{"event_type": event.event_type, "agent_id": event.agent_id, "payload": event.payload, "created_at": event.created_at.isoformat()} for event in events],
    )


@router.get("/eval/latest", response_model=EvalLatestResponse)
async def eval_latest(session: AsyncSession = Depends(get_session)):
    run = (
        await session.execute(select(EvaluationRun).options(selectinload(EvaluationRun.cases)).order_by(EvaluationRun.created_at.desc()).limit(1))
    ).scalar_one_or_none()
    if not run:
        created = await EvaluationRunner().run_once(reason="bootstrap_latest")
        run = (
            await session.execute(select(EvaluationRun).options(selectinload(EvaluationRun.cases)).where(EvaluationRun.id == created.id))
        ).scalar_one()
    return EvalLatestResponse(
        run_id=run.id,
        summary=run.summary,
        cases=[{"case_id": case.case_id, "prompt": case.prompt, "scores": case.scores, "failed": case.failed} for case in run.cases],
    )


@router.post("/prompt-review", response_model=PromptReviewResponse)
async def prompt_review(payload: PromptReviewRequest, session: AsyncSession = Depends(get_session)):
    run = None
    if payload.evaluation_run_id:
        run = (
            await session.execute(
                select(EvaluationRun).options(selectinload(EvaluationRun.cases)).where(EvaluationRun.id == payload.evaluation_run_id)
            )
        ).scalar_one_or_none()
        if not run:
            raise AppError("evaluation_run_not_found", "Evaluation run was not found", 404)
    else:
        run = (
            await session.execute(select(EvaluationRun).options(selectinload(EvaluationRun.cases)).order_by(EvaluationRun.created_at.desc()).limit(1))
        ).scalar_one_or_none()
    failed_ids = [case.id for case in run.cases if case.failed] if run else []
    context = SharedContext(job_id="prompt-review", conversation_state=[ConversationTurn(role="system", content="Review failed evaluations")], context_budget=ContextBudget(total=2048))
    context.tool_outputs["failed_evaluations"] = failed_ids
    await MetaPromptImprovementAgent(EventBus()).execute(context)
    review = PromptReview(failed_eval_ids=failed_ids, diffs=context.tool_outputs["prompt_diffs"])
    session.add(review)
    await session.commit()
    return PromptReviewResponse(review_id=review.id, diffs=review.diffs)


@router.post("/eval/rerun-failed", response_model=RerunFailedResponse)
async def rerun_failed():
    run = await EvaluationRunner().run_once(reason="rerun_failed", only_failed=True)
    return RerunFailedResponse(run_id=run.id, rerun_case_count=run.summary["case_count"], summary=run.summary)
