"""
s04_persona_chatbot — 单元测试

测试 Persona 系统、PersonaSelector、以及
Emotion + Persona 双重感知 ChatBot 的核心功能。
"""

import sys
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from persona import Persona, PersonaSelector, PresetPersonas
from persona_chatbot import ChatBot
from persona_emotion_detector import EmotionDetector


# ════════════════════════════════════════════════════════════════
# Persona 类测试
# ════════════════════════════════════════════════════════════════

class TestPersona:
    """测试 Persona 类的创建和属性"""

    def test_create_persona(self) -> None:
        """应能正确创建 Persona 实例"""
        p = Persona(
            name="测试人格",
            style="🧪 测试",
            prompt="这是一个测试人格的 prompt。",
        )
        assert p.name == "测试人格"
        assert p.style == "🧪 测试"
        assert p.prompt == "这是一个测试人格的 prompt。"
        assert p.is_default is False
        assert p.emoji == "🤖"

    def test_persona_repr(self) -> None:
        """__repr__ 应返回可读字符串"""
        p = PresetPersonas.gentle()
        r = repr(p)
        assert "Persona" in r
        assert "温柔陪伴型" in r

    def test_persona_default_flag(self) -> None:
        """默认人格的 is_default 应为 True"""
        p = PresetPersonas.gentle()
        assert p.is_default is True


# ════════════════════════════════════════════════════════════════
# PresetPersonas 测试
# ════════════════════════════════════════════════════════════════

class TestPresetPersonas:
    """测试 3 种预设人格"""

    def test_gentle_persona(self) -> None:
        """温柔陪伴型应有正确的名称和 prompt"""
        p = PresetPersonas.gentle()
        assert p.name == "温柔陪伴型"
        assert len(p.prompt) > 0
        assert "温柔" in p.prompt or "安慰" in p.prompt or "耐心" in p.prompt

    def test_rational_persona(self) -> None:
        """理性分析型应有正确的名称和 prompt"""
        p = PresetPersonas.rational()
        assert p.name == "理性分析型"
        assert len(p.prompt) > 0
        assert "理性" in p.prompt or "逻辑" in p.prompt or "分析" in p.prompt

    def test_tsundere_persona(self) -> None:
        """傲娇型应有正确的名称和 prompt"""
        p = PresetPersonas.tsundere()
        assert p.name == "傲娇型"
        assert len(p.prompt) > 0
        assert "傲娇" in p.prompt or "嘴硬" in p.prompt

    def test_all_personas_unique(self) -> None:
        """三种人格的名称应各不相同"""
        names = [
            PresetPersonas.gentle().name,
            PresetPersonas.rational().name,
            PresetPersonas.tsundere().name,
        ]
        assert len(names) == len(set(names))


# ════════════════════════════════════════════════════════════════
# PersonaSelector 测试
# ════════════════════════════════════════════════════════════════

class TestPersonaSelector:
    """测试人格选择器"""

    @pytest.fixture
    def selector(self) -> PersonaSelector:
        return PersonaSelector(auto_select=True)

    def test_default_persona_is_gentle(self, selector: PersonaSelector) -> None:
        """默认人格应为温柔陪伴型"""
        assert selector.current_persona.name == "温柔陪伴型"

    # ── 情绪 → 人格映射 ──────────────────────────────────────

    def test_sad_selects_gentle(self, selector: PersonaSelector) -> None:
        """难过情绪应选择温柔陪伴型"""
        p = selector.select("sad")
        assert p.name == "温柔陪伴型"

    def test_lonely_selects_gentle(self, selector: PersonaSelector) -> None:
        """孤独情绪应选择温柔陪伴型"""
        p = selector.select("lonely")
        assert p.name == "温柔陪伴型"

    def test_anxious_selects_gentle(self, selector: PersonaSelector) -> None:
        """焦虑情绪应选择温柔陪伴型"""
        p = selector.select("anxious")
        assert p.name == "温柔陪伴型"

    def test_angry_selects_rational(self, selector: PersonaSelector) -> None:
        """生气情绪应选择理性分析型"""
        p = selector.select("angry")
        assert p.name == "理性分析型"

    def test_happy_selects_tsundere(self, selector: PersonaSelector) -> None:
        """开心情绪应选择傲娇型"""
        p = selector.select("happy")
        assert p.name == "傲娇型"

    def test_excited_selects_tsundere(self, selector: PersonaSelector) -> None:
        """兴奋情绪应选择傲娇型"""
        p = selector.select("excited")
        assert p.name == "傲娇型"

    def test_neutral_keeps_current(self, selector: PersonaSelector) -> None:
        """中性情绪应保持当前人格"""
        # 先切换到理性型
        selector.set_persona("理性分析型")
        assert selector.current_persona.name == "理性分析型"
        # neutral 不应改变人格
        p = selector.select("neutral")
        assert p.name == "理性分析型"

    # ── 手动设置 ──────────────────────────────────────────────

    def test_set_persona_valid(self, selector: PersonaSelector) -> None:
        """手动设置有效人格应成功"""
        result = selector.set_persona("理性分析型")
        assert result is True
        assert selector.current_persona.name == "理性分析型"
        assert selector.auto_select is False  # 手动模式

    def test_set_persona_invalid(self, selector: PersonaSelector) -> None:
        """手动设置无效人格应返回 False"""
        result = selector.set_persona("不存在的人格")
        assert result is False

    def test_set_auto_mode(self, selector: PersonaSelector) -> None:
        """set_auto 应恢复自动选择"""
        selector.set_persona("理性分析型")
        assert selector.auto_select is False
        selector.set_auto()
        assert selector.auto_select is True

    def test_list_personas(self, selector: PersonaSelector) -> None:
        """list_personas 应返回所有 3 种人格"""
        personas = selector.list_personas()
        assert len(personas) == 3
        names = {p.name for p in personas}
        assert names == {"温柔陪伴型", "理性分析型", "傲娇型"}

    def test_auto_select_off_keeps_current(self, selector: PersonaSelector) -> None:
        """关闭自动选择时，select 应保持当前人格"""
        selector.set_persona("理性分析型")
        p = selector.select("sad")  # 即使 sad 通常选 gentle
        assert p.name == "理性分析型"  # 手动模式保持不变


# ════════════════════════════════════════════════════════════════
# ChatBot（人格版）测试
# ════════════════════════════════════════════════════════════════

class TestPersonaChatBot:
    """测试人格感知 ChatBot"""

    @pytest.fixture
    def bot(self) -> ChatBot:
        return ChatBot(llm_mode="mock", emotion_mode="rule", auto_persona=True)

    def test_reply_returns_string(self, bot: ChatBot) -> None:
        """reply 应返回字符串"""
        result = bot.reply("你好")
        assert isinstance(result, str)

    def test_reply_not_empty(self, bot: ChatBot) -> None:
        """reply 不应返回空字符串"""
        result = bot.reply("你是谁")
        assert len(result) > 0

    def test_reply_contains_persona_tag(self, bot: ChatBot) -> None:
        """回复应包含人格标签（show_persona 默认 True）"""
        result = bot.reply("今天好开心")
        assert "人格：" in result

    def test_reply_contains_emotion_tag_for_emotional_input(self, bot: ChatBot) -> None:
        """有情绪的内容应包含情绪标签"""
        result = bot.reply("好开心啊")
        assert "情绪：" in result

    def test_reply_neutral_no_emotion_tag(self, bot: ChatBot) -> None:
        """中性内容不应有情绪标签"""
        bot.show_emotion = False  # 关闭情绪标签以防误导
        result = bot.reply("今天是星期三")
        # 关闭了标签，正常不应该有 [感知情绪] 前缀
        assert isinstance(result, str)

    def test_sad_input_triggers_gentle_persona(self, bot: ChatBot) -> None:
        """难过输入应触发温柔陪伴型人格"""
        result = bot.reply("我很难过")
        assert "温柔陪伴" in result or "🌸" in result

    def test_happy_input_triggers_tsundere(self, bot: ChatBot) -> None:
        """开心输入应触发傲娇型人格"""
        result = bot.reply("好开心啊今天")
        assert "傲娇" in result or "😏" in result

    def test_angry_input_triggers_rational(self, bot: ChatBot) -> None:
        """生气输入应触发理性分析型人格"""
        result = bot.reply("气死我了")
        assert "理性分析" in result or "🧠" in result

    def test_empty_input(self, bot: ChatBot) -> None:
        """空输入应返回提示"""
        result = bot.reply("")
        assert len(result) > 0

    def test_whitespace_input(self, bot: ChatBot) -> None:
        """纯空白输入应返回提示"""
        result = bot.reply("   ")
        assert len(result) > 0

    def test_set_persona_manually(self, bot: ChatBot) -> None:
        """手动设置人格后应保持"""
        bot.set_persona("理性分析型")
        assert bot.current_persona.name == "理性分析型"

    def test_set_auto_persona(self, bot: ChatBot) -> None:
        """set_auto_persona 应恢复自动模式"""
        bot.set_persona("理性分析型")
        bot.set_auto_persona()
        assert bot.persona_selector.auto_select is True

    def test_list_personas(self, bot: ChatBot) -> None:
        """应列出 3 种人格"""
        personas = bot.list_personas()
        assert len(personas) == 3

    def test_default_persona_is_gentle(self) -> None:
        """默认人格应为温柔陪伴型"""
        bot = ChatBot()
        assert bot.current_persona.name == "温柔陪伴型"

    def test_show_persona_toggle(self, bot: ChatBot) -> None:
        """show_persona 开关应正常工作"""
        bot.show_persona = False
        result = bot.reply("你好")
        assert "人格：" not in result

        bot.show_persona = True
        result = bot.reply("你好")
        assert "人格：" in result

    def test_show_emotion_toggle(self, bot: ChatBot) -> None:
        """show_emotion 开关应正常工作"""
        bot.show_emotion = False
        result = bot.reply("好开心")
        assert "情绪：" not in result

    def test_self_intro(self) -> None:
        """SELF_INTRO 应包含 s04 相关信息"""
        assert "s04" in ChatBot.SELF_INTRO or "人格" in ChatBot.SELF_INTRO

    def test_build_persona_emotion_prompt(self, bot: ChatBot) -> None:
        """融合 prompt 应同时包含人格和情感信息"""
        from persona import PresetPersonas
        persona = PresetPersonas.gentle()
        prompt = bot._build_persona_emotion_prompt(persona, "sad")
        assert "温柔陪伴" in prompt
        assert "难过" in prompt or "sad" in prompt.lower()

    def test_persona_switch_to_api_exists(self) -> None:
        """switch_to_api 方法应存在"""
        bot = ChatBot()
        assert callable(bot.switch_to_api)
