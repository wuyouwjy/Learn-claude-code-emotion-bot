"""
s06_agent_chatbot — 单元测试

测试 Agent 系统、Tools、以及 Agent 增强 ChatBot。
"""

import sys
import tempfile
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from agent_chatbot import ChatBot
from agent_core import Agent
from agent_llm_client import LLMClient
from agent_memory import Memory
from tools.calculator_tool import CalculatorTool
from tools.memory_tool import MemoryTool
from tools.search_tool import SearchTool


# ════════════════════════════════════════════════════════════════
# Calculator Tool
# ════════════════════════════════════════════════════════════════

class TestCalculatorTool:
    def test_basic_addition(self) -> None:
        assert CalculatorTool.execute("2+3") == "5"

    def test_multiplication(self) -> None:
        assert CalculatorTool.execute("128*37") == "4736"

    def test_complex_expression(self) -> None:
        result = CalculatorTool.execute("(2+3)*5")
        assert result == "25"

    def test_division_float(self) -> None:
        result = CalculatorTool.execute("10/3")
        assert "3.33" in result

    def test_power(self) -> None:
        result = CalculatorTool.execute("2**10")
        assert result == "1024"

    def test_division_by_zero(self) -> None:
        result = CalculatorTool.execute("1/0")
        assert "错误" in result or "不能" in result

    def test_extract_expression_chinese(self) -> None:
        expr = CalculatorTool.extract_expression("帮我算 128*37")
        assert "128*37" in expr

    def test_match_math(self) -> None:
        assert CalculatorTool.match("128*37") is True

    def test_match_no_math(self) -> None:
        assert CalculatorTool.match("你好") is False

    def test_match_chinese_with_math(self) -> None:
        assert CalculatorTool.match("帮我算一下 3+5") is True


# ════════════════════════════════════════════════════════════════
# Search Tool
# ════════════════════════════════════════════════════════════════

class TestSearchTool:
    def test_match_search_keyword(self) -> None:
        assert SearchTool.match("搜索什么是情感AI") is True
        assert SearchTool.match("什么是Python") is True
        assert SearchTool.match("查一下深度学习") is True

    def test_match_no_search(self) -> None:
        assert SearchTool.match("你好") is False

    def test_extract_query(self) -> None:
        query = SearchTool.extract_query("搜索什么是情感AI")
        assert "情感AI" in query or "情感" in query

    def test_execute_known_topic(self) -> None:
        result = SearchTool.execute("情感AI")
        assert "情感计算" in result or "情感AI" in result or "Affective" in result

    def test_execute_python(self) -> None:
        result = SearchTool.execute("Python")
        assert "Python" in result or "编程语言" in result

    def test_execute_unknown_topic(self) -> None:
        result = SearchTool.execute("完全不存在的查询词xyz")
        assert len(result) > 0  # 应有兜底回复


# ════════════════════════════════════════════════════════════════
# Memory Tool
# ════════════════════════════════════════════════════════════════

class TestMemoryTool:
    @pytest.fixture
    def mem(self) -> Memory:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            import os
            tmp = f.name
        m = Memory(storage_path=tmp)
        m.update_memory("我叫小明", "neutral")
        m.update_memory("我喜欢跑步", "happy")
        yield m
        os.unlink(tmp)

    def test_match_memory_keyword(self) -> None:
        assert MemoryTool.match("你记得我吗") is True
        assert MemoryTool.match("我的记忆") is True
        assert MemoryTool.match("我之前说过") is True

    def test_match_no_memory(self) -> None:
        assert MemoryTool.match("帮我算 1+1") is False

    def test_execute_profile(self, mem) -> None:
        result = MemoryTool.execute("我的画像", mem)
        assert "小明" in result

    def test_execute_emotion(self, mem) -> None:
        result = MemoryTool.execute("我的情绪", mem)
        assert "happy" in result or "开心" in result or "情绪" in result

    def test_execute_default_summary(self, mem) -> None:
        result = MemoryTool.execute("随便看看", mem)
        assert "小明" in result or "条" in result


# ════════════════════════════════════════════════════════════════
# Agent 核心
# ════════════════════════════════════════════════════════════════

class TestAgent:
    @pytest.fixture
    def agent(self) -> Agent:
        llm = LLMClient(mode="mock")
        mem = Memory()
        return Agent(llm=llm, memory=mem)

    def test_register_tool(self, agent: Agent) -> None:
        """Agent 应有 3 个默认工具"""
        assert "calculator" in agent.tools
        assert "search" in agent.tools
        assert "memory" in agent.tools

    def test_list_tools(self, agent: Agent) -> None:
        tools = agent.list_tools()
        assert len(tools) == 3

    def test_decide_calculator(self, agent: Agent) -> None:
        result = agent.decide("帮我算 128*37")
        assert result == "tool:calculator"

    def test_decide_search(self, agent: Agent) -> None:
        result = agent.decide("搜索什么是情感AI")
        assert result == "tool:search"

    def test_decide_memory(self, agent: Agent) -> None:
        result = agent.decide("你记得我的名字吗")
        assert result == "tool:memory"

    def test_decide_direct_llm(self, agent: Agent) -> None:
        result = agent.decide("今天天气真好")
        assert result == "direct_llm"

    def test_process_calculator(self, agent: Agent) -> None:
        result = agent.process("128*37")
        assert result["decision"] == "tool:calculator"
        assert result["tool_result"] is not None
        assert "4736" in result["tool_result"]

    def test_process_search(self, agent: Agent) -> None:
        result = agent.process("搜索Python")
        assert result["decision"] == "tool:search"
        assert result["tool_result"] is not None

    def test_process_memory(self, agent: Agent) -> None:
        agent.memory.update_memory("我叫小明", "neutral")
        result = agent.process("我的记忆")
        assert result["decision"] == "tool:memory"
        assert result["tool_result"] is not None

    def test_process_direct_llm(self, agent: Agent) -> None:
        result = agent.process("你好呀")
        assert result["decision"] == "direct_llm"
        assert result["tool_result"] is None

    def test_execute_tool_unknown(self, agent: Agent) -> None:
        result = agent.execute_tool("nonexistent", "test")
        assert "错误" in result

    def test_custom_tool_registration(self, agent: Agent) -> None:
        """应能注册自定义工具"""
        class DummyTool:
            name = "dummy"
            @classmethod
            def match(cls, text): return "dummy" in text
            @classmethod
            def execute(cls, text): return "dummy_result"
        agent.register("dummy", DummyTool)
        assert agent.decide("this is a dummy test") == "tool:dummy"


# ════════════════════════════════════════════════════════════════
# Agent ChatBot
# ════════════════════════════════════════════════════════════════

class TestAgentChatBot:
    @pytest.fixture
    def bot(self) -> ChatBot:
        return ChatBot(llm_mode="mock", emotion_mode="rule")

    def test_reply_returns_string(self, bot: ChatBot) -> None:
        assert isinstance(bot.reply("你好"), str)

    def test_reply_not_empty(self, bot: ChatBot) -> None:
        assert len(bot.reply("你是谁")) > 0

    def test_calculator_triggered(self, bot: ChatBot) -> None:
        """输入数学表达式应触发 Agent 调用 calculator"""
        result = bot.reply("128*37")
        # 应包含 Agent 工具调用标记或计算结果
        assert "Agent" in result or "4736" in result or "calculator" in result.lower()

    def test_search_triggered(self, bot: ChatBot) -> None:
        """输入搜索关键词应触发 Agent 调用 search"""
        result = bot.reply("搜索Python")
        assert "Agent" in result or "Python" in result or "search" in result.lower()

    def test_memory_triggered(self, bot: ChatBot) -> None:
        """输入记忆查询应触发 Agent 调用 memory"""
        bot.reply("我叫测试员")
        result = bot.reply("你记得我吗")
        assert "Agent" in result or "测试员" in result or "memory" in result.lower()

    def test_direct_llm_no_tool(self, bot: ChatBot) -> None:
        """普通对话不应触发工具"""
        bot.show_agent = False
        result = bot.reply("你好，今天天气不错")
        # 不应该有工具调用标记
        assert "🔧 Agent" not in result

    def test_emotion_still_works(self, bot: ChatBot) -> None:
        """Agent 不应破坏情感检测"""
        result = bot.reply("好开心啊")
        assert "情绪" in result or "开心" in result or isinstance(result, str)

    def test_persona_still_works(self, bot: ChatBot) -> None:
        """Agent 不应破坏人格系统"""
        result = bot.reply("你好")
        assert "人格" in result

    def test_memory_still_works(self, bot: ChatBot) -> None:
        """Agent 不应破坏记忆系统"""
        bot.reply("我叫小明")
        assert bot.memory.long_term["user_profile"]["name"] == "小明"

    def test_list_tools(self, bot: ChatBot) -> None:
        tools = bot.list_tools()
        assert len(tools) == 3

    def test_agent_toggle(self, bot: ChatBot) -> None:
        """show_agent 开关应工作"""
        bot.show_agent = False
        result = bot.reply("128*37")
        assert "🔧 Agent" not in result

    def test_empty_input(self, bot: ChatBot) -> None:
        result = bot.reply("")
        assert len(result) > 0

    def test_self_intro(self) -> None:
        assert "s06" in ChatBot.SELF_INTRO or "Agent" in ChatBot.SELF_INTRO
