import ast
import contextlib
import io

from src.tools.contracts import Tool

BLOCKED_NAMES = {"open", "exec", "eval", "__import__", "compile", "input"}
ALLOWED_BUILTINS = {"range": range, "len": len, "sum": sum, "min": min, "max": max, "print": print, "abs": abs, "round": round}


class PythonCodeSandbox(Tool):
    name = "python_code_sandbox"

    async def _run(self, payload: dict) -> dict:
        code = payload.get("code")
        if not isinstance(code, str) or not code.strip():
            raise ValueError("code must be a non-empty string")
        tree = ast.parse(code, mode="exec")
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id in BLOCKED_NAMES:
                return {"stdout": "", "stderr": f"blocked name: {node.id}", "exit_code": 2}
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                return {"stdout": "", "stderr": "imports are disabled in sandbox", "exit_code": 2}
        stdout = io.StringIO()
        stderr = io.StringIO()
        exit_code = 0
        try:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                exec(compile(tree, "<sandbox>", "exec"), {"__builtins__": ALLOWED_BUILTINS}, {})
        except Exception as exc:
            exit_code = 1
            stderr.write(f"{type(exc).__name__}: {exc}")
        return {"stdout": stdout.getvalue(), "stderr": stderr.getvalue(), "exit_code": exit_code}

