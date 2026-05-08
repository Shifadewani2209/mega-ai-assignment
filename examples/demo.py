"""Example usage and integration test."""

import asyncio
from src.core.orchestration import AgentOrchestrator
from src.logging import configure_logging, get_logger

logger = get_logger(__name__)


async def example_query_execution():
    """Demonstrate the full orchestration pipeline."""
    configure_logging()

    orchestrator = AgentOrchestrator(max_context_tokens=8192)

    # Example queries
    queries = [
        "What is the capital of France?",
        "Explain the difference between machine learning and deep learning",
        "How does photosynthesis work and what are its two main stages?",
    ]

    for query in queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print('='*60)

        context = await orchestrator.execute(query)

        print(f"\nJob ID: {context.job_id}")
        print(f"Tokens Used: {context.tokens_used}/{context.max_context_tokens}")
        print(f"Remaining Budget: {context.remaining_budget()}")
        print(f"Policy Violations: {len(context.policy_violations)}")
        print(f"Citations: {len(context.citations)}")

        print(f"\nAgents Executed ({len(context.execution_history)}):")
        for agent_output in context.execution_history:
            print(f"  - {agent_output.agent_type.value}: {agent_output.tokens_used} tokens, {agent_output.execution_time_ms:.1f}ms")

        print(f"\nExecution Summary:")
        if "synthesis" in context.agent_outputs:
            synthesis_output = context.agent_outputs["synthesis"].output
            if "final_answer" in synthesis_output:
                print(f"  Final Answer: {synthesis_output['final_answer'][:100]}...")

        if context.policy_violations:
            print(f"\nPolicy Violations:")
            for violation in context.policy_violations:
                print(f"  - {violation.violation_type} ({violation.severity}): {violation.message}")


if __name__ == "__main__":
    asyncio.run(example_query_execution())
