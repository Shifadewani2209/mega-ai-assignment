# Testing Guide

## Test Structure

```
tests/
├── test_core.py          # Core functionality tests (SharedContext, Agents)
└── test_integration.py   # Integration tests (Full pipeline, API)
```

## Running Tests

### All Tests

```bash
pytest tests/ -v
```

### Specific Test File

```bash
pytest tests/test_core.py -v
```

### Specific Test Class

```bash
pytest tests/test_core.py::TestSharedContext -v
```

### Specific Test

```bash
pytest tests/test_core.py::TestSharedContext::test_budget_reserve -v
```

### With Coverage

```bash
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html
```

### Fast Tests Only (skip slow)

```bash
pytest tests/ -v -m "not slow"
```

## Test Categories

### Unit Tests (test_core.py)

- **SharedContext**: Context management, budgeting, citations, violations
- **OrchestratorAgent**: Routing decisions, query analysis
- **RetrievalAgent**: Multi-hop retrieval, provenance tracking
- **Token Budgeting**: Budget enforcement, policy violations
- **Citations**: Citation creation and tracking

### Integration Tests (test_integration.py)

- **Full Pipeline**: End-to-end agent orchestration
- **Database Initialization**: Schema creation
- **API Endpoints**: HTTP interface testing
- **Evaluation Harness**: Test case generation and scoring
- **Context Snapshots**: State serialization

## Test Patterns

### Testing Async Code

```python
@pytest.mark.asyncio
async def test_async_function():
    result = await some_async_function()
    assert result is not None
```

### Testing with Fixtures

```python
@pytest.fixture
def context():
    return SharedContext(
        job_id="test_job",
        query="test query",
        max_context_tokens=8192
    )

def test_with_fixture(context):
    assert context.max_context_tokens == 8192
```

### Testing Database Operations

```python
@pytest.mark.asyncio
async def test_database_query():
    async with AsyncSessionLocal() as db:
        stmt = select(ExecutionJob)
        result = await db.execute(stmt)
        jobs = result.scalars().all()
        assert len(jobs) >= 0
```

## Mocking

### Mocking Tools

```python
from unittest.mock import AsyncMock, MagicMock, patch

@pytest.mark.asyncio
async def test_with_mocked_tool():
    mock_tool = AsyncMock(return_value={"result": "data"})
    # Use mock_tool in test
```

### Mocking Database

```python
@pytest.fixture
def mock_db():
    return AsyncMock()
```

## Test Data

### Using Fixtures for Setup

```python
@pytest.fixture
def sample_context():
    context = SharedContext(...)
    context.add_agent_output(...)
    return context
```

### Using generate_sample_data.py

```bash
python scripts/generate_sample_data.py
```

Then tests can query the database directly.

## Continuous Integration

### Running Tests in Docker

```bash
docker compose exec api pytest tests/ -v
```

### Pre-commit Hooks

```bash
# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Performance Testing

### Profiling Agent Execution

```python
import time

async def test_orchestrator_performance():
    orchestrator = AgentOrchestrator()
    start = time.time()
    context = await orchestrator.execute("Test query")
    elapsed = time.time() - start
    
    assert elapsed < 5.0  # Should complete in < 5 seconds
```

### Memory Usage

```python
import tracemalloc

def test_memory_usage():
    tracemalloc.start()
    # ... run code ...
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    assert peak < 100_000_000  # Less than 100MB
```

## Debugging Tests

### Verbose Output

```bash
pytest tests/ -vv -s
```

### Stop on First Failure

```bash
pytest tests/ -x
```

### Drop into Debugger on Failure

```bash
pytest tests/ --pdb
```

### Show Print Statements

```bash
pytest tests/ -s
```

## Test Coverage Goals

- **Unit Tests**: 80%+ coverage of core logic
- **Integration Tests**: 70%+ coverage of public APIs
- **Overall**: 75%+ coverage

### Check Coverage

```bash
pytest tests/ --cov=src --cov-report=term-missing
```

## Marking Tests

```python
@pytest.mark.slow
async def test_slow_operation():
    # Long-running test
    pass

@pytest.mark.integration
def test_api_integration():
    # Integration test
    pass
```

## Common Issues

### Test Fails with "Event Loop"

**Problem**: `RuntimeError: Event loop is closed`

**Solution**: Use the event_loop fixture:
```python
@pytest.fixture
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()
```

### Database Lock Error

**Problem**: `LockError: database is locked`

**Solution**: Ensure tests don't share database instances:
```python
@pytest.mark.asyncio
async def test_with_fresh_db():
    await drop_db()
    await init_db()
```

### Async Test Not Running

**Problem**: Test is marked `@pytest.mark.asyncio` but doesn't run

**Solution**: Ensure pytest-asyncio is installed:
```bash
pip install pytest-asyncio
```

## Best Practices

1. **Keep tests focused**: One assertion per test when possible
2. **Use fixtures**: Avoid code duplication
3. **Test edge cases**: Not just happy paths
4. **Mock external services**: Don't call real APIs
5. **Clean up**: Use fixtures with proper teardown
6. **Name clearly**: Test names should describe what they test
7. **Use markers**: Tag tests for selective running

## Example Test Suite

```python
@pytest.fixture
def orchestrator():
    return AgentOrchestrator(max_context_tokens=8192)

@pytest.mark.asyncio
async def test_orchestrator_simple_query(orchestrator):
    """Test orchestrator handles simple queries."""
    context = await orchestrator.execute("2+2=?")
    assert context.tokens_used > 0
    assert len(context.execution_history) > 0

@pytest.mark.asyncio
async def test_orchestrator_complex_query(orchestrator):
    """Test orchestrator handles complex queries."""
    complex_query = "Compare and contrast AI and ML, then explain implications"
    context = await orchestrator.execute(complex_query)
    assert context.agent_outputs.get("decomposition") is not None

@pytest.mark.asyncio
@pytest.mark.slow
async def test_full_evaluation_pipeline(orchestrator):
    """Test complete evaluation harness."""
    from src.evaluation.harness import EvaluationHarness
    
    harness = EvaluationHarness(orchestrator)
    async with AsyncSessionLocal() as db:
        run_id = await harness.run_evaluation(db)
        assert run_id is not None
```

## References

- [pytest documentation](https://docs.pytest.org/)
- [pytest-asyncio](https://pytest-asyncio.readthedocs.io/)
- [FastAPI testing guide](https://fastapi.tiangolo.com/advanced/testing-dependencies/)
