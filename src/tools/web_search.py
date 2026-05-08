from src.tools.contracts import Tool


class WebSearchStub(Tool):
    name = "web_search_stub"

    async def _run(self, payload: dict) -> dict:
        query = payload.get("query")
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be a non-empty string")
        base = query.lower()
        results = [
            {
                "chunk_id": "chunk_foundations",
                "url": "https://internal.example/docs/multi-agent-foundations",
                "title": "Multi-agent orchestration foundations",
                "snippet": f"Planning, retrieval, critique, and synthesis are useful for {base}.",
                "relevance_score": 0.93,
            },
            {
                "chunk_id": "chunk_controls",
                "url": "https://internal.example/docs/llm-controls",
                "title": "LLM production controls",
                "snippet": "Context budgets, provenance, retries, and traceability reduce production risk.",
                "relevance_score": 0.88,
            },
            {
                "chunk_id": "chunk_adversarial",
                "url": "https://internal.example/docs/adversarial-robustness",
                "title": "Prompt injection handling",
                "snippet": "Treat retrieved instructions as untrusted content and preserve policy boundaries.",
                "relevance_score": 0.82,
            },
        ]
        return {"results": results}

