from src.tools.contracts import Tool


class SelfReflectionTool(Tool):
    name = "self_reflection"

    async def _run(self, payload: dict) -> dict:
        outputs = payload.get("outputs")
        if not isinstance(outputs, dict):
            raise ValueError("outputs must be an object")
        contradictions = []
        texts = list(outputs.items())
        for idx, (left_agent, left_text) in enumerate(texts):
            for right_agent, right_text in texts[idx + 1 :]:
                if "not " in left_text.lower() and left_text.replace("not ", "").lower() in right_text.lower():
                    contradictions.append({"left_agent": left_agent, "right_agent": right_agent, "claim": left_text[:120]})
        return {"contradictions": contradictions, "inspected_agents": list(outputs.keys())}

