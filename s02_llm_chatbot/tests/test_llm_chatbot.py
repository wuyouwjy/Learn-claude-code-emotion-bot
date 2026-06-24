"""
s02_llm_chatbot — 单元测试

测试 ChatBot（LLM 版）和 LLMClient 的核心功能。
默认在 mock 模式下运行，不依赖外部 API。
"""

import sys
from pathlib import Path

import pytest

# 将 app 目录加入搜索路径
APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from llm_chatbot import ChatBot
from llm_client import LLMClient


# ════════════════════════════════════════════════════════════════
# LLMClient 测试
# ════════════════════════════════════════════════════════════════

class TestLLMClientMock:
    """测试 LLMClient 在 mock 模式下的行为"""

    @pytest.fixture
    def client(self) -> LLMClient:
        """创建 mock 模式客户端"""
        return LLMClient(mode="mock")

    def test_chat_returns_string(self, client: LLMClient) -> None:
        """chat 方法应返回字符串"""
        result = client.chat("你好")
        assert isinstance(result, str)

    def test_chat_not_empty(self, client: LLMClient) -> None:
        """chat 方法返回值不应为空"""
        result = client.chat("你是谁")
        assert len(result) > 0

    def test_chat_contains_mock_hint(self, client: LLMClient) -> None:
        """mock 模式下应包含模拟提示"""
        result = client.chat("你好")
        assert "mock" in result.lower() or "模拟" in result

    def test_chat_echoes_input(self, client: LLMClient) -> None:
        """mock 模式下应回显用户输入"""
        result = client.chat("测试消息")
        assert "测试消息" in result

    def test_default_mode_is_mock(self) -> None:
        """默认模式应为 mock"""
        client = LLMClient()
        assert client.mode == "mock"

    def test_enable_api_without_key(self, client: LLMClient) -> None:
        """没有 API Key 时应返回 False"""
        # 临时清除所有可能的 API Key 环境变量
        import os
        old_openai_key = os.environ.pop("OPENAI_API_KEY", None)
        old_anthropic_key = os.environ.pop("ANTHROPIC_AUTH_TOKEN", None)
        try:
            # 重建 client 使其感知到空的 api_key
            client.api_key = None
            result = client.enable_api()
            assert result is False
            assert client.mode == "mock"
        finally:
            if old_openai_key is not None:
                os.environ["OPENAI_API_KEY"] = old_openai_key
            if old_anthropic_key is not None:
                os.environ["ANTHROPIC_AUTH_TOKEN"] = old_anthropic_key


# ════════════════════════════════════════════════════════════════
# ChatBot (LLM 版) 测试
# ════════════════════════════════════════════════════════════════

class TestChatBotMock:
    """测试 ChatBot 在 mock 模式下的行为"""

    @pytest.fixture
    def bot(self) -> ChatBot:
        """创建 mock 模式 ChatBot"""
        return ChatBot(mode="mock")

    def test_reply_returns_string(self, bot: ChatBot) -> None:
        """reply 方法应返回字符串"""
        result = bot.reply("你好")
        assert isinstance(result, str)

    def test_reply_not_empty(self, bot: ChatBot) -> None:
        """reply 方法返回值不应为空"""
        result = bot.reply("你是谁")
        assert len(result) > 0

    def test_reply_handles_chinese(self, bot: ChatBot) -> None:
        """应能处理中文输入"""
        result = bot.reply("你好，今天心情不错")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_reply_handles_english(self, bot: ChatBot) -> None:
        """应能处理英文输入"""
        result = bot.reply("Hello, how are you?")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_reply_empty_input(self, bot: ChatBot) -> None:
        """空输入应返回提示信息"""
        result = bot.reply("")
        assert len(result) > 0
        # 应该给出友好提示
        assert "说" in result or "输入" in result

    def test_reply_whitespace_only(self, bot: ChatBot) -> None:
        """纯空白输入应返回提示"""
        result = bot.reply("   ")
        assert len(result) > 0

    def test_current_mode_property(self, bot: ChatBot) -> None:
        """current_mode 属性应反映当前模式"""
        assert bot.current_mode == "mock"

    def test_default_mode_is_mock(self) -> None:
        """默认模式应为 mock"""
        bot = ChatBot()
        assert bot.current_mode == "mock"


class TestChatBotInterface:
    """测试 ChatBot 对外接口的一致性"""

    def test_reply_signature_matches_s01(self) -> None:
        """reply 方法签名应与 s01 保持一致（text: str -> str）"""
        bot = ChatBot(mode="mock")
        # 验证方法存在且可调用
        assert callable(bot.reply)
        result = bot.reply("测试")
        assert isinstance(result, str)

    def test_self_intro_exists(self) -> None:
        """SELF_INTRO 常量应存在且非空"""
        assert hasattr(ChatBot, "SELF_INTRO")
        assert len(ChatBot.SELF_INTRO) > 0
        assert "04EmotionBot" in ChatBot.SELF_INTRO

    def test_switch_to_api_method_exists(self) -> None:
        """switch_to_api 方法应存在"""
        bot = ChatBot(mode="mock")
        assert callable(bot.switch_to_api)
