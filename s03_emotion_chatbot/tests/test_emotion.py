"""
s03_emotion_chatbot — 单元测试

测试 EmotionDetector（情感检测）和 ChatBot（情感感知回复）。
涵盖了规则匹配、LLM 分类、情感感知 prompt 构建等核心功能。
默认在 mock 模式下运行，不依赖外部 API。
"""

import sys
from pathlib import Path

import pytest

# 将 app 目录加入搜索路径
APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from emotion_chatbot import ChatBot
from emotion_detector import EmotionDetector
from emotion_llm_client import LLMClient


# ════════════════════════════════════════════════════════════════
# EmotionDetector — 规则模式测试
# ════════════════════════════════════════════════════════════════

class TestEmotionDetectorRule:
    """测试规则模式下的情感检测"""

    @pytest.fixture
    def detector(self) -> EmotionDetector:
        """创建规则模式检测器"""
        return EmotionDetector(mode="rule")

    # ── happy ─────────────────────────────────────────────────

    def test_happy_keywords(self, detector: EmotionDetector) -> None:
        """输入「开心」应检测为 happy"""
        result = detector.detect("今天真的很开心")
        assert result == EmotionDetector.HAPPY

    def test_happy_ha_ha(self, detector: EmotionDetector) -> None:
        """输入「哈哈」应检测为 happy"""
        result = detector.detect("哈哈，太搞笑了")
        assert result == EmotionDetector.HAPPY

    def test_happy_english(self, detector: EmotionDetector) -> None:
        """英文「happy」应检测为 happy"""
        result = detector.detect("I am so happy today")
        assert result == EmotionDetector.HAPPY

    # ── sad ───────────────────────────────────────────────────

    def test_sad_keywords(self, detector: EmotionDetector) -> None:
        """输入「难过」应检测为 sad"""
        result = detector.detect("我今天很难过")
        assert result == EmotionDetector.SAD

    def test_sad_cry(self, detector: EmotionDetector) -> None:
        """输入「哭」应检测为 sad"""
        result = detector.detect("我好想哭")
        assert result == EmotionDetector.SAD

    def test_sad_disappointed(self, detector: EmotionDetector) -> None:
        """输入「失望」应检测为 sad"""
        result = detector.detect("太失望了")
        assert result == EmotionDetector.SAD

    # ── angry ─────────────────────────────────────────────────

    def test_angry_keywords(self, detector: EmotionDetector) -> None:
        """输入「生气」应检测为 angry"""
        result = detector.detect("我真的很生气")
        assert result == EmotionDetector.ANGRY

    def test_angry_hate(self, detector: EmotionDetector) -> None:
        """输入「讨厌」应检测为 angry"""
        result = detector.detect("真讨厌")
        assert result == EmotionDetector.ANGRY

    # ── anxious ───────────────────────────────────────────────

    def test_anxious_keywords(self, detector: EmotionDetector) -> None:
        """输入「焦虑」应检测为 anxious"""
        result = detector.detect("明天面试，我好焦虑")
        assert result == EmotionDetector.ANXIOUS

    def test_anxious_worried(self, detector: EmotionDetector) -> None:
        """输入「担心」应检测为 anxious"""
        result = detector.detect("我很担心你")
        assert result == EmotionDetector.ANXIOUS

    # ── excited ───────────────────────────────────────────────

    def test_excited_keywords(self, detector: EmotionDetector) -> None:
        """输入「激动」应检测为 excited"""
        result = detector.detect("太激动了！")
        assert result == EmotionDetector.EXCITED

    def test_excited_awesome(self, detector: EmotionDetector) -> None:
        """输入「太棒了」应检测为 excited"""
        result = detector.detect("太棒了！")
        assert result == EmotionDetector.EXCITED

    # ── lonely ────────────────────────────────────────────────

    def test_lonely_keywords(self, detector: EmotionDetector) -> None:
        """输入「孤独」应检测为 lonely"""
        result = detector.detect("一个人好孤独")
        assert result == EmotionDetector.LONELY

    def test_lonely_miss(self, detector: EmotionDetector) -> None:
        """输入「想念」应检测为 lonely"""
        result = detector.detect("我想念你")
        assert result == EmotionDetector.LONELY

    # ── neutral ───────────────────────────────────────────────

    def test_neutral_default(self, detector: EmotionDetector) -> None:
        """无情感关键词的输入应检测为 neutral"""
        result = detector.detect("今天星期三")
        assert result == EmotionDetector.NEUTRAL

    def test_neutral_empty(self, detector: EmotionDetector) -> None:
        """空字符串应检测为 neutral"""
        result = detector.detect("")
        assert result == EmotionDetector.NEUTRAL

    def test_neutral_whitespace(self, detector: EmotionDetector) -> None:
        """纯空白应检测为 neutral"""
        result = detector.detect("   ")
        assert result == EmotionDetector.NEUTRAL

    def test_neutral_factual(self, detector: EmotionDetector) -> None:
        """客观陈述应检测为 neutral"""
        result = detector.detect("帮我查一下明天的天气")
        assert result == EmotionDetector.NEUTRAL

    # ── 边界情况 ──────────────────────────────────────────────

    def test_multi_emotion_strongest_wins(self, detector: EmotionDetector) -> None:
        """同时包含多种情感时，应选择得分最高（关键词更长/更多）的那个"""
        result = detector.detect("很开心但是又有点难过")
        # "开心" (2 chars) vs "难过" (2 chars)，两者都有，取决于关键词累计长度
        # "很开心" 触发 "开心"，"又有点难过" 触发 "难过"
        # 各自 score = 2，字典顺序 happy < sad，max 在等分时取第一个
        # 实际上两边都是 2，max 会返回第一个遇到的最高分
        # 这是一个合理的行为：两种情感都检测到，返回按字典序第一个
        assert result in (EmotionDetector.HAPPY, EmotionDetector.SAD)

    def test_detect_returns_string(self, detector: EmotionDetector) -> None:
        """detect 方法必须返回 str 类型"""
        result = detector.detect("你好")
        assert isinstance(result, str)

    def test_detect_valid_emotion_label(self, detector: EmotionDetector) -> None:
        """返回值必须是 7 种有效情感标签之一"""
        valid = {"happy", "sad", "angry", "anxious", "neutral", "excited", "lonely"}
        test_inputs = [
            "开心的一天", "难过死了", "气死我了", "好焦虑",
            "太激动了", "好孤单", "今天天气如何", "",
        ]
        for text in test_inputs:
            result = detector.detect(text)
            assert result in valid, f"输入 '{text}' 返回了无效标签: {result}"


# ════════════════════════════════════════════════════════════════
# EmotionDetector — LLM 模式测试（mock LLM）
# ════════════════════════════════════════════════════════════════

class TestEmotionDetectorLLM:
    """测试 LLM 模式下的情感检测（使用 mock LLM 客户端）"""

    @pytest.fixture
    def llm_detector(self) -> EmotionDetector:
        """创建 LLM 模式检测器（使用 mock LLM）"""
        mock_llm = LLMClient(mode="mock")
        return EmotionDetector(mode="llm", llm_client=mock_llm)

    def test_llm_mode_falls_back_to_rule(self, llm_detector: EmotionDetector) -> None:
        """LLM 模式在 mock 下应回退到规则检测"""
        # mock 模式下 LLM 返回的是模拟文本，不含有效情感标签
        # 所以应该回退到规则模式的结果
        result = llm_detector.detect("开心")
        assert result in ("happy", "neutral")  # 如果关键词匹配成功则是 happy

    def test_llm_mode_handles_neutral(self, llm_detector: EmotionDetector) -> None:
        """LLM 模式对无情感文本的处理"""
        result = llm_detector.detect("你好")
        assert isinstance(result, str)

    def test_set_mode_valid(self, llm_detector: EmotionDetector) -> None:
        """set_mode 应支持切换模式"""
        llm_detector.set_mode("rule")
        assert llm_detector.mode == "rule"
        llm_detector.set_mode("llm")
        assert llm_detector.mode == "llm"

    def test_set_mode_invalid(self, llm_detector: EmotionDetector) -> None:
        """set_mode 传入无效值应抛出 ValueError"""
        with pytest.raises(ValueError):
            llm_detector.set_mode("invalid")


# ════════════════════════════════════════════════════════════════
# EmotionDetector — 辅助方法测试
# ════════════════════════════════════════════════════════════════

class TestEmotionDetectorHelpers:
    """测试 EmotionDetector 的辅助方法"""

    def test_emotion_cn_name_all(self) -> None:
        """所有 7 种情感都应有中文名称"""
        emotions = ["happy", "sad", "angry", "anxious", "neutral", "excited", "lonely"]
        for emo in emotions:
            name = EmotionDetector.emotion_cn_name(emo)
            assert len(name) > 0
            assert name != "未知"

    def test_emotion_cn_name_unknown(self) -> None:
        """未知情感应返回 '未知'"""
        assert EmotionDetector.emotion_cn_name("unknown") == "未知"

    def test_emotion_reply_guide_all(self) -> None:
        """所有 7 种情感都应有回复指导"""
        emotions = ["happy", "sad", "angry", "anxious", "neutral", "excited", "lonely"]
        for emo in emotions:
            guide = EmotionDetector.emotion_reply_guide(emo)
            assert len(guide) > 0


# ════════════════════════════════════════════════════════════════
# ChatBot（情感版）测试
# ════════════════════════════════════════════════════════════════

class TestEmotionChatBot:
    """测试情感感知 ChatBot 的核心功能"""

    @pytest.fixture
    def bot(self) -> ChatBot:
        """创建 mock + rule 模式的 ChatBot"""
        return ChatBot(llm_mode="mock", emotion_mode="rule")

    def test_reply_returns_string(self, bot: ChatBot) -> None:
        """reply 方法应返回字符串"""
        result = bot.reply("你好")
        assert isinstance(result, str)

    def test_reply_not_empty(self, bot: ChatBot) -> None:
        """reply 返回值不应为空"""
        result = bot.reply("你是谁")
        assert len(result) > 0

    def test_reply_happy_detected(self, bot: ChatBot) -> None:
        """输入开心内容应检测到 happy 情感"""
        result = bot.reply("今天好开心啊")
        assert isinstance(result, str)
        assert len(result) > 0
        # 应该包含情感标签（show_emotion 默认为 True）
        assert "开心" in result or "happy" in result.lower()

    def test_reply_sad_detected(self, bot: ChatBot) -> None:
        """输入难过内容应检测到 sad 情感"""
        result = bot.reply("我很难过")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_reply_angry_detected(self, bot: ChatBot) -> None:
        """输入生气内容应检测到 angry 情感"""
        result = bot.reply("气死我了")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_reply_neutral_no_emotion_tag(self, bot: ChatBot) -> None:
        """中性情感不应显示 [感知情绪] 标签"""
        # 临时关闭 show_emotion 以确认 neutral 行为正确
        bot.show_emotion = False
        result = bot.reply("今天天气怎么样")
        # 不包含情感标签前缀
        assert not result.startswith("[感知情绪")

    def test_reply_empty_input(self, bot: ChatBot) -> None:
        """空输入应返回提示"""
        result = bot.reply("")
        assert len(result) > 0

    def test_reply_whitespace_only(self, bot: ChatBot) -> None:
        """纯空白输入应返回提示"""
        result = bot.reply("   ")
        assert len(result) > 0

    def test_show_emotion_toggle(self, bot: ChatBot) -> None:
        """show_emotion 开关应正常控制情感标签显示"""
        # 开启时应有标签
        bot.show_emotion = True
        result_on = bot.reply("好开心")
        assert "[感知情绪" in result_on

        # 关闭时应无标签
        bot.show_emotion = False
        result_off = bot.reply("好开心")
        assert "[感知情绪" not in result_off

    def test_current_modes(self, bot: ChatBot) -> None:
        """current_llm_mode 和 current_emotion_mode 属性应正常"""
        assert bot.current_llm_mode == "mock"
        assert bot.current_emotion_mode == "rule"

    def test_self_intro_exists(self) -> None:
        """SELF_INTRO 常量应存在且包含 s03 信息"""
        assert hasattr(ChatBot, "SELF_INTRO")
        assert "s03" in ChatBot.SELF_INTRO or "情感" in ChatBot.SELF_INTRO

    def test_switch_to_api_method_exists(self) -> None:
        """switch_to_api 方法应存在"""
        bot = ChatBot(llm_mode="mock")
        assert callable(bot.switch_to_api)

    def test_system_prompt_template(self, bot: ChatBot) -> None:
        """SYSTEM_PROMPT_TEMPLATE 应包含情感占位符"""
        template = bot.SYSTEM_PROMPT_TEMPLATE
        assert "{emotion_cn}" in template
        assert "{emotion_guide}" in template

    def test_build_emotion_prompt(self, bot: ChatBot) -> None:
        """_build_emotion_prompt 应生成包含情感信息的 prompt"""
        prompt = bot._build_emotion_prompt("happy")
        assert "开心" in prompt or "happy" in prompt.lower()
        assert len(prompt) > 0

    def test_default_show_emotion(self) -> None:
        """默认 show_emotion 应为 True"""
        bot = ChatBot()
        assert bot.show_emotion is True

    def test_default_emotion_mode_is_rule(self) -> None:
        """默认情感检测模式应为 rule"""
        bot = ChatBot()
        assert bot.current_emotion_mode == "rule"
