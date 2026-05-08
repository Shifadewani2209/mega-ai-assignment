# Architecture

```mermaid
flowchart LR
  Client -->|POST /query/stream| API[FastAPI API]
  API --> SSE[SSE Event Stream]
  API --> Orch[Orchestrator Agent]
  Orch --> Ctx[(Shared Context)]
  Orch --> Decomp[Decomposition]
  Orch --> Retrieval[Retrieval]
  Orch --> Compression[Compression]
  Orch --> Critique[Critique]
  Orch --> Synthesis[Synthesis]
  Retrieval --> Tools[Tool Registry]
  Critique --> Tools
  Tools --> DB[(PostgreSQL)]
  API --> Trace[(Execution Traces)]
  Worker --> Eval[Evaluation Runner]
  Eval --> DB
  API --> Redis[(Redis)]
  Logs[Dozzle] --> Containers
```

## Design Principles

The system uses one `SharedContext` as the only communication medium between agents. Agents do not call each other directly. The orchestrator dynamically selects agents from request semantics and context budget pressure, logs the routing decision, and executes agents against the shared object.

The code separates API schemas, database models, agents, tools, evaluation, tracing, and core runtime concerns. Tool behavior is contract based: every tool returns explicit success or failure state, latency, retry count, and acceptance status.

## Runtime Flow

1. `/query/stream` creates a job and streams lifecycle events over SSE.
2. The orchestrator reserves context budget, chooses agents, and records routing reasoning.
3. Decomposition emits typed subtasks and dependency gates.
4. Retrieval performs multi-hop retrieval over stub chunks and records citation provenance.
5. Critique scores specific claims and flags contradictory spans.
6. Synthesis creates the final answer and sentence-level provenance map.
7. The trace can be reconstructed with `/trace/{job_id}`.

## Failure Handling

Tools implement backend retries with explicit states: `timeout`, `malformed_input`, `empty_result`, and `execution_error`. Context budget violations are recorded as policy violations and are not silently truncated.

