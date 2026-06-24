"""
s07_proactive_chatbot — Agent 核心控制器

与 s06 功能一致：工具注册、意图识别、工具路由。
"""

from typing import Any


class Agent:
    def __init__(self, llm: Any, memory: Any = None, show_tool_usage: bool = True) -> None:
        from tools.calculator_tool import CalculatorTool
        from tools.memory_tool import MemoryTool
        from tools.search_tool import SearchTool

        self.llm = llm
        self.memory = memory
        self.show_tool_usage = show_tool_usage
        self.tools: dict[str, Any] = {}
        self.register("calculator", CalculatorTool)
        self.register("search", SearchTool)
        self.register("memory", MemoryTool)

    def register(self, name: str, tool_cls: Any) -> None:
        self.tools[name] = tool_cls

    def list_tools(self) -> list[dict[str, str]]:
        return [{"name": n, "description": getattr(t, "description", "")} for n, t in self.tools.items()]

    def decide(self, text: str) -> str:
        default_order = ["calculator", "search", "memory"]
        all_names = list(self.tools.keys())
        ordered = [n for n in default_order if n in all_names]
        ordered += [n for n in all_names if n not in ordered]
        for name in ordered:
            tool = self.tools.get(name)
            if tool and hasattr(tool, "match") and tool.match(text):
                return f"tool:{name}"
        return "direct_llm"

    def execute_tool(self, tool_name: str, text: str) -> str:
        tool = self.tools.get(tool_name)
        if tool is None:
            return f"[Agent 错误] 未找到工具: {tool_name}"
        try:
            if tool_name == "calculator":
                return tool.execute(tool.extract_expression(text))
            elif tool_name == "search":
                return tool.execute(tool.extract_query(text))
            elif tool_name == "memory":
                return tool.execute(text, self.memory)
            else:
                if hasattr(tool, "extract_query"):
                    return tool.execute(tool.extract_query(text))
                return tool.execute(text)
        except Exception as e:
            return f"[工具执行失败] {tool_name}: {type(e).__name__}: {e}"

    def process(self, text: str) -> dict[str, Any]:
        decision = self.decide(text)
        result: dict[str, Any] = {"decision": decision, "tool_result": None, "tool_name": None}
        if decision.startswith("tool:"):
            result["tool_name"] = decision.split(":", 1)[1]
            result["tool_result"] = self.execute_tool(result["tool_name"], text)
        return result
