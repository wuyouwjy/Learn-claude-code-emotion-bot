"""
s01_cli_chatbot — ChatBot 单元测试

使用 pytest 对 ChatBot.reply() 方法进行测试，
覆盖所有已实现的规则匹配场景。
"""

import pytest

# 因为 app 目录不是包，用 sys.path 方式导入
import sys
from pathlib import Path

# 将 app 目录加入搜索路径
APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from chatbot import ChatBot


@pytest.fixture
def bot() -> ChatBot:
    """测试夹具：创建一个全新的 ChatBot 实例"""
    return ChatBot()


class TestChatBotGreeting:
    """测试「你好」相关回复"""

    def test_greeting_chinese(self, bot: ChatBot) -> None:
        """输入「你好」应返回友好问候"""
        result = bot.reply("你好")
        assert "你好" in result
        assert len(result) > 0

    def test_greeting_english_hello(self, bot: ChatBot) -> None:
        """输入「hello」应返回友好问候"""
        result = bot.reply("hello")
        assert "你好" in result

    def test_greeting_english_hi(self, bot: ChatBot) -> None:
        """输入「hi」应返回友好问候"""
        result = bot.reply("hi")
        assert "你好" in result

    def test_greeting_with_extra_spaces(self, bot: ChatBot) -> None:
        """输入带空格的「你好」应正确处理"""
        result = bot.reply("  你好  ")
        assert "你好" in result


class TestChatBotIntro:
    """测试「你是谁」相关回复"""

    def test_intro_chinese(self, bot: ChatBot) -> None:
        """输入「你是谁」应返回自我介绍"""
        result = bot.reply("你是谁")
        assert "04EmotionBot" in result
        assert len(result) > 0

    def test_intro_chinese_with_question_mark(self, bot: ChatBot) -> None:
        """输入「你是谁？」应返回自我介绍"""
        result = bot.reply("你是谁？")
        assert "04EmotionBot" in result

    def test_intro_english(self, bot: ChatBot) -> None:
        """输入「who are you」应返回自我介绍"""
        result = bot.reply("who are you")
        assert "04EmotionBot" in result


class TestChatBotFarewell:
    """测试「再见」相关回复"""

    def test_farewell_chinese(self, bot: ChatBot) -> None:
        """输入「再见」应返回告别语"""
        result = bot.reply("再见")
        assert "再见" in result
        assert len(result) > 0

    def test_farewell_baibai(self, bot: ChatBot) -> None:
        """输入「拜拜」应返回告别语"""
        result = bot.reply("拜拜")
        assert "再见" in result

    def test_farewell_english_bye(self, bot: ChatBot) -> None:
        """输入「bye」应返回告别语"""
        result = bot.reply("bye")
        assert "再见" in result


class TestChatBotThanks:
    """测试「谢谢」相关回复"""

    def test_thanks_chinese(self, bot: ChatBot) -> None:
        """输入「谢谢」应返回礼貌回复"""
        result = bot.reply("谢谢")
        assert len(result) > 0

    def test_thanks_english(self, bot: ChatBot) -> None:
        """输入「thank you」应返回礼貌回复"""
        result = bot.reply("thank you")
        assert len(result) > 0


class TestChatBotDefault:
    """测试未知输入 / 默认回复"""

    def test_unknown_input(self, bot: ChatBot) -> None:
        """输入无法识别的文本应返回默认回复"""
        result = bot.reply("今天天气怎么样")
        assert len(result) > 0
        # 默认回复应该给出提示
        assert "理解" in result or "识别" in result

    def test_empty_input(self, bot: ChatBot) -> None:
        """输入空字符串应返回默认回复"""
        result = bot.reply("")
        assert len(result) > 0

    def test_random_english(self, bot: ChatBot) -> None:
        """输入无意义英文应返回默认回复"""
        result = bot.reply("asdfghjkl")
        assert len(result) > 0


class TestChatBotReplyType:
    """测试返回值类型"""

    def test_reply_returns_string(self, bot: ChatBot) -> None:
        """reply 方法必须返回 str 类型"""
        result = bot.reply("你好")
        assert isinstance(result, str)

    def test_reply_never_empty(self, bot: ChatBot) -> None:
        """reply 方法返回的字符串不能为空"""
        test_inputs = ["你好", "你是谁", "再见", "谢谢", "随机文本", "", "hello"]
        for text in test_inputs:
            result = bot.reply(text)
            assert len(result) > 0, f"输入 '{text}' 返回了空字符串"
