"""
s06_agent_chatbot — Agent 核心控制器

Agent 是聊天机器人的"决策中枢"，负责：
  1. 意图识别 — 判断用户是否需要工具辅助
  2. 工具路由 — 将请求分发给合适的 Tool
  3. 结果整合 — 将工具输出交给 LLM 润色或直接返回

当前使用规则匹配（rule-based routing）做意图识别，
预留 LLM-based routing 扩展接口。

工具注册表（Tool Registry）：
  agent.register("calculator", CalculatorTool)
  agent.register("search", SearchTool)
  agent.register("memory", MemoryTool)
"""

from typing import Any, Optional

from tools.calculator_tool import CalculatorTool
from tools.memory_tool import MemoryTool
from tools.search_tool import SearchTool


class Agent:
    """Agent 控制器。

    管理工具注册、意图识别、工具调用和结果整合。
    是 s06 架构中连接"感知层"和"执行层"的核心纽带。

    Attributes:
        tools: 已注册的工具字典 {name: ToolClass}。
        llm: LLMClient 实例（用于结果润色）。
        memory: Memory 实例（供 MemoryTool 使用）。
        show_tool_usage: 是否在回复中展示工具调用信息。
    """

    def __init__(self, llm: Any, memory: Any = None, show_tool_usage: bool = True) -> None:
        """初始化 Agent。

        Args:
            llm: LLMClient 实例。
            memory: Memory 实例（可选）。
            show_tool_usage: 是否展示工具调用信息。
        """
        self.llm: Any = llm
        self.memory: Any = memory
        self.show_tool_usage: bool = show_tool_usage

        # 工具注册表：名称 → 工具模块
        self.tools: dict[str, Any] = {}

        # 注册内置工具
        self._register_defaults()

    # ── 工具管理 ──────────────────────────────────────────────

    def register(self, name: str, tool_cls: Any) -> None:
        """注册一个工具。

        Args:
            name: 工具名称。
            tool_cls: 工具类（需实现 match + execute 方法）。
        """
        self.tools[name] = tool_cls

    def list_tools(self) -> list[dict[str, str]]:
        """列出所有已注册工具。

        Returns:
            list[dict]: 工具信息列表。
        """
        return [
            {"name": name, "description": getattr(t, "description", "无描述")}
            for name, t in self.tools.items()
        ]

    # ── 核心决策 ──────────────────────────────────────────────

    def decide(self, text: str) -> str:
        """意图识别：判断用户输入应该走工具还是直接 LLM。

        按优先级顺序检查所有已注册工具：
          1. calculator → 数学计算
          2. search → 知识查询
          3. memory → 记忆查询
          4. 默认为 direct_llm

        Args:
            text: 用户输入文本。

        Returns:
            str: 决策结果。
                格式为 "tool:<tool_name>" 或 "direct_llm"。
        """
        # 按默认优先级 + 自定义工具动态遍历
        # 优先级：内置工具（calculator > search > memory）→ 自定义工具（注册顺序）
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
        """执行指定工具并返回结果。

        Args:
            tool_name: 工具名称。
            text: 用户输入文本（用于提取参数）。

        Returns:
            str: 工具执行结果。
        """
        tool = self.tools.get(tool_name)
        if tool is None:
            return f"[Agent 错误] 未找到工具: {tool_name}"

        try:
            # 提取参数
            if tool_name == "calculator":
                expression = tool.extract_expression(text)
                return tool.execute(expression)
            elif tool_name == "search":
                query = tool.extract_query(text)
                return tool.execute(query)
            elif tool_name == "memory":
                return tool.execute(text, self.memory)
            else:
                # 通用执行（其他工具）
                if hasattr(tool, "extract_query"):
                    param = tool.extract_query(text)
                    return tool.execute(param)
                else:
                    return tool.execute(text)
        except Exception as e:
            return f"[工具执行失败] {tool_name}: {type(e).__name__}: {e}"

    def process(self, text: str) -> dict[str, Any]:
        """完整的 Agent 处理流程：决策 → 执行 → 返回。

        Args:
            text: 用户输入文本。

        Returns:
            dict: {
                "decision": "tool:calculator" | "tool:search" | ... | "direct_llm",
                "tool_result": str | None,  # 工具执行结果（direct_llm 时为 None）
                "tool_name": str | None,    # 调用的工具名称
            }
        """
        decision = self.decide(text)
        result: dict[str, Any] = {
            "decision": decision,
            "tool_result": None,
            "tool_name": None,
        }

        if decision.startswith("tool:"):
            tool_name = decision.split(":", 1)[1]
            result["tool_name"] = tool_name
            result["tool_result"] = self.execute_tool(tool_name, text)

        return result

    # ── 私有方法 ──────────────────────────────────────────────

    def _register_defaults(self) -> None:
        """注册内置的默认工具。"""
        self.register("calculator", CalculatorTool)
        self.register("search", SearchTool)
        self.register("memory", MemoryTool)
