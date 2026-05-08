import re

from sqlalchemy import text

from src.db.session import SessionLocal
from src.tools.contracts import Tool


class NaturalLanguageSQLTool(Tool):
    name = "natural_language_sql"

    async def _run(self, payload: dict) -> dict:
        question = payload.get("question")
        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be a non-empty string")
        normalized = question.lower()
        if "evaluation" in normalized or "eval" in normalized:
            sql = "select id, status, summary, created_at from evaluation_runs order by created_at desc limit 5"
        elif "tool" in normalized:
            sql = "select tool_name, status, count(*) as calls from tool_calls group by tool_name, status order by calls desc"
        elif "trace" in normalized or "job" in normalized:
            sql = "select id, status, created_at from jobs order by created_at desc limit 5"
        else:
            sql = "select count(*) as jobs from jobs"
        if not re.match(r"^select\s", sql, re.I):
            raise ValueError("only generated SELECT statements are allowed")
        async with SessionLocal() as session:
            rows = (await session.execute(text(sql))).mappings().all()
        return {"sql": sql, "rows": [dict(row) for row in rows]}

