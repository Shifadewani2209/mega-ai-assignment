# Multi-Agent LLM Orchestration Platform

Production-shaped FastAPI platform for multi-agent orchestration, structured tool calling, context budget management, streaming observability, and reproducible evaluation.

## What It Builds

This repository implements a local multi-agent system with:

- Dynamic orchestrator routing instead of a hardcoded chain
- Agents for decomposition, retrieval, critique, synthesis, compression, and prompt improvement
- Shared context object as the only communication channel between agents
- Structured tool contracts with retries, failure states, latency logging, and acceptance tracking
- Context budget management with policy violation recording
- SSE streaming for active agent, tokens, tools, retries, errors, and remaining budget
- SQLAlchemy models for jobs, traces, tool calls, evaluations, and prompt reviews
- Built-in 15-case evaluation harness without external eval frameworks
- Docker Compose stack with API, worker, PostgreSQL, Redis, and Dozzle log viewer

## Architecture

```mermaid
flowchart LR
  Client --> API[FastAPI]
  API -->|SSE| Client
  API --> Orchestrator
  Orchestrator --> Context[(Shared Context)]
  Context --> Agents[Decomposition / Retrieval / Critique / Synthesis / Compression]
  Agents --> Tools[Web Search Stub / Python Sandbox / NL SQL / Self Reflection]
  Tools --> Postgres[(PostgreSQL)]
  Worker --> Evaluations
  Evaluations --> Postgres
  API --> Redis[(Redis)]
  Logs[Dozzle] --> Docker
```

## Quick Start

```bash
docker compose up --build
```

API: `http://localhost:8000`

Logs: `http://localhost:8081`

Run a streaming query:

macOS/Linux/Git Bash:

```bash
curl -N -X POST http://localhost:8000/query/stream \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"Explain a safe multi-agent RAG workflow with citations\",\"context_budget\":4096}"
```

PowerShell:

```powershell
$body = @{
  query = "Explain a safe multi-agent RAG workflow with citations"
  context_budget = 4096
} | ConvertTo-Json

Invoke-WebRequest `
  -Uri "http://localhost:8000/query/stream" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body `
  -UseBasicParsing
```

## Endpoints

Exactly five endpoints are exposed:

- `POST /query/stream`
- `GET /trace/{job_id}`
- `GET /eval/latest`
- `POST /prompt-review`
- `POST /eval/rerun-failed`

All request and response bodies use Pydantic schemas. Errors are machine-readable:

```json
{"error":{"code":"job_not_found","message":"Job ... was not found","details":{}}}
```

## Agent Responsibilities

`Orchestrator Agent` dynamically chooses agents, execution order, retry posture, and context allocation. It logs routing decisions and reasoning.

`Decomposition Agent` turns ambiguous requests into typed subtasks and dependency graphs.

`Retrieval Agent` performs stubbed retrieval over structured chunks, demonstrates multi-hop reasoning across two chunks, and records citation provenance.

`Critique Agent` scores specific claims, detects contradictions, and avoids whole-output-only feedback.

`Synthesis Agent` resolves available evidence into a final answer with sentence-level provenance.

`Compression Agent` preserves structured data while compressing conversational filler when budget pressure appears.

`Meta Prompt Improvement Agent` reads failed evaluations and proposes structured prompt diffs with justification. It never auto-applies prompt changes.

## Evaluation Design

The eval harness includes 15 cases:

- 5 factual cases
- 5 ambiguous cases
- 5 adversarial or prompt-injection cases

Each case is scored on correctness, citation accuracy, contradiction resolution quality, tool efficiency, context budget compliance, and critique agreement quality. Every score includes a numeric value and written justification. Runs are stored in PostgreSQL with prompts, outputs, scores, traces, timestamps, and deterministic case IDs so they can be diffed.

## Observability

Logs are structured JSON with timestamp, job ID, event type, agent ID, latency, token count, input hash, output hash, and policy violations. Execution traces are persisted and reconstructable through `GET /trace/{job_id}`.

## Known Limitations

This is a production-grade architecture scaffold, not a hosted LLM integration. Retrieval and LLM behavior are deterministic stubs so the system can run locally without external credentials. Redis is included for production parity, though the local SSE path uses an in-process event bus. SQL generation is intentionally constrained to safe read-only templates.

## Future Improvements

- Add provider adapters for OpenAI, Anthropic, and local inference
- Move SSE fanout to Redis streams for multi-replica API deployments
- Replace metadata table creation with Alembic migrations
- Add distributed worker queues for long-running evaluations
- Add authentication, tenant isolation, and rate limits
