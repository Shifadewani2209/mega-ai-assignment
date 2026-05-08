import pytest

from src.tools.python_sandbox import PythonCodeSandbox


@pytest.mark.asyncio
async def test_python_sandbox_blocks_imports():
    result = await PythonCodeSandbox().run({"code": "import os\nprint(os.environ)"}, job_id="test", agent_id="agent")
    assert result.output["exit_code"] == 2
    assert "imports are disabled" in result.output["stderr"]

