from src.tools.nl_sql import NaturalLanguageSQLTool
from src.tools.python_sandbox import PythonCodeSandbox
from src.tools.self_reflection import SelfReflectionTool
from src.tools.web_search import WebSearchStub


class ToolRegistry:
    def __init__(self) -> None:
        self.tools = {
            "web_search_stub": WebSearchStub(),
            "python_code_sandbox": PythonCodeSandbox(),
            "natural_language_sql": NaturalLanguageSQLTool(),
            "self_reflection": SelfReflectionTool(),
        }

    def get(self, name: str):
        return self.tools[name]

