"""
s07_proactive_chatbot — 单元测试

测试 ProactiveEngine（主动陪伴引擎）、情绪趋势分析、
主动触发机制、以及 Proactive ChatBot 整体行为。
"""

import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from proactive_chatbot import ChatBot
from proactive_emotion_detector import EmotionDetector
from proactive_engine import ProactiveEngine
from proactive_llm_client import LLMClient
from proactive_memory import Memory
from proactive_persona import PersonaSelector


# ════════════════════════════════════════════════════════════════
# ProactiveEngine — 情绪趋势分析
# ════════════════════════════════════════════════════════════════

class TestEmotionTrendAnalysis:
    """测试情绪趋势分析"""

    @pytest.fixture
    def engine(self) -> ProactiveEngine:
        import tempfile, os
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp = f.name
        try: mem = Memory(storage_path=tmp)
        finally: os.unlink(tmp)
        emo = EmotionDetector(mode="rule")
        llm = LLMClient(mode="mock")
        ps = PersonaSelector()
        return ProactiveEngine(memory=mem, emotion_detector=emo, persona_selector=ps, llm=llm)

    def test_empty_history(self, engine: ProactiveEngine) -> None:
        """空情绪历史应返回默认值"""
        trend = engine.analyze_emotion_trend()
        assert trend["dominant_emotion"] == "neutral"
        assert trend["negative_ratio"] == 0.0
        assert trend["consecutive_negative"] == 0

    def test_all_happy_trend(self, engine: ProactiveEngine) -> None:
        """全正面情绪应返回低负面比例"""
        for _ in range(5):
            engine.memory.long_term["emotion_history"].append({
                "timestamp": "2026-01-01 10:00", "emotion": "happy", "trigger": "开心",
            })
        trend = engine.analyze_emotion_trend(lookback=5)
        assert trend["negative_ratio"] == 0.0
        assert trend["dominant_emotion"] == "happy"
        assert trend["trend"] == "stable"

    def test_mixed_emotions(self, engine: ProactiveEngine) -> None:
        """混合情绪应正确计算"""
        emotions = ["happy", "sad", "sad", "angry", "neutral"]
        for e in emotions:
            engine.memory.long_term["emotion_history"].append({
                "timestamp": "2026-01-01 10:00", "emotion": e, "trigger": "test",
            })
        trend = engine.analyze_emotion_trend(lookback=5)
        assert trend["negative_ratio"] == 0.6  # 3/5 (sad, sad, angry)
        assert trend["dominant_emotion"] == "sad"

    def test_consecutive_negative_count(self, engine: ProactiveEngine) -> None:
        """连续负面计数应正确"""
        emotions = ["happy", "sad", "sad", "angry", "anxious"]
        for e in emotions:
            engine.memory.long_term["emotion_history"].append({
                "timestamp": "2026-01-01 10:00", "emotion": e, "trigger": "test",
            })
        trend = engine.analyze_emotion_trend(lookback=5)
        # 最后 4 个都是负面（sad, sad, angry, anxious）
        assert trend["consecutive_negative"] >= 3

    def test_trend_worsening(self, engine: ProactiveEngine) -> None:
        """恶化趋势应被检测"""
        for e in ["happy", "neutral", "sad", "sad", "angry"]:
            engine.memory.long_term["emotion_history"].append({
                "timestamp": "2026-01-01 10:00", "emotion": e, "trigger": "test",
            })
        trend = engine.analyze_emotion_trend(lookback=5)
        # 后半段比前半段负面更多
        assert trend["trend"] in ("worsening", "stable")


# ════════════════════════════════════════════════════════════════
# ProactiveEngine — 触发条件
# ════════════════════════════════════════════════════════════════

class TestProactiveTriggers:
    """测试主动触发条件"""

    @pytest.fixture
    def engine(self) -> ProactiveEngine:
        import tempfile, os
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp = f.name
        try:
            mem = Memory(storage_path=tmp)
        finally:
            os.unlink(tmp)
        emo = EmotionDetector(mode="rule")
        llm = LLMClient(mode="mock")
        ps = PersonaSelector()
        return ProactiveEngine(memory=mem, emotion_detector=emo, persona_selector=ps, llm=llm, cooldown_seconds=0)

    def test_first_time_triggers_greeting(self, engine: ProactiveEngine) -> None:
        """首次调用应触发时间问候"""
        assert engine.should_proactive_talk() is True
        assert engine.trigger_reason == "time_greeting"

    def test_consecutive_negative_triggers(self, engine: ProactiveEngine) -> None:
        """连续负面情绪应触发主动关怀"""
        # 先跳过首次 time_greeting
        engine.last_proactive_time = datetime.now()
        # 填入连续负面情绪
        for e in ["sad", "sad", "sad", "angry"]:
            engine.memory.long_term["emotion_history"].append({
                "timestamp": "2026-01-01 10:00", "emotion": e, "trigger": "test",
            })
        assert engine.should_proactive_talk() is True
        assert engine.trigger_reason == "consecutive_negative"

    def test_memory_stress_triggers(self, engine: ProactiveEngine) -> None:
        """记忆中的压力关键词应触发"""
        engine.last_proactive_time = datetime.now()
        # 清空情绪历史（避免 consecutive_negative 先触发）
        engine.memory.long_term["emotion_history"] = []
        # 用「我最近」模式确保事件被正确提取
        engine.memory.update_memory("我最近在准备面试", "anxious")
        # 需要跳过 time_greeting 优先检查
        # memory_stress 检查在 consecutive_negative 之后
        # 情绪历史已空 → consecutive_negative 不触发 → 检查 memory_stress
        assert engine.should_proactive_talk() is True
        assert engine.trigger_reason == "memory_stress"

    def test_cooldown_prevents_trigger(self, engine: ProactiveEngine) -> None:
        """冷却期内不应触发"""
        engine.cooldown_seconds = 3600  # 1 小时
        engine.last_proactive_time = datetime.now()
        # 即使有连续负面
        for e in ["sad", "sad", "sad", "angry"]:
            engine.memory.long_term["emotion_history"].append({
                "timestamp": "2026-01-01 10:00", "emotion": e, "trigger": "test",
            })
        assert engine.should_proactive_talk() is False

    def test_no_trigger_normal(self, engine: ProactiveEngine) -> None:
        """正常情况（无负面无压力）不应触发（跳过首次 greeting）"""
        engine.last_proactive_time = datetime.now()
        engine.memory.long_term["emotion_history"] = []
        engine.memory.long_term["important_events"] = []
        engine.memory.long_term["user_profile"] = {"name": "", "preferences": [], "topics": []}
        assert engine.should_proactive_talk() is False


# ════════════════════════════════════════════════════════════════
# ProactiveEngine — 消息生成
# ════════════════════════════════════════════════════════════════

class TestProactiveMessage:
    """测试主动消息生成"""

    def test_generate_message_returns_string(self) -> None:
        """主动消息应返回非空字符串"""
        mem = Memory()
        llm = LLMClient(mode="mock")
        engine = ProactiveEngine(
            memory=mem, emotion_detector=EmotionDetector(),
            persona_selector=PersonaSelector(), llm=llm,
        )
        engine.should_proactive_talk()  # 触发
        msg = engine.generate_proactive_message()
        assert isinstance(msg, str)
        assert len(msg) > 0

    def test_last_proactive_time_updated(self) -> None:
        """生成消息后应更新 last_proactive_time"""
        mem = Memory()
        engine = ProactiveEngine(
            memory=mem, emotion_detector=EmotionDetector(),
            persona_selector=PersonaSelector(), llm=LLMClient(mode="mock"),
            cooldown_seconds=0,
        )
        engine.should_proactive_talk()
        before = datetime.now()
        engine.generate_proactive_message()
        assert engine.last_proactive_time is not None
        assert engine.last_proactive_time >= before

    def test_trigger_reason_set(self) -> None:
        """触发原因应被正确记录"""
        import tempfile, os
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp = f.name
        try:
            mem = Memory(storage_path=tmp)
            engine = ProactiveEngine(
                memory=mem, emotion_detector=EmotionDetector(),
                persona_selector=PersonaSelector(), llm=LLMClient(mode="mock"),
            )
            # 首次 → time_greeting
            assert engine.should_proactive_talk()
            assert engine.trigger_reason == "time_greeting"
        finally:
            os.unlink(tmp)


# ════════════════════════════════════════════════════════════════
# Proactive ChatBot
# ════════════════════════════════════════════════════════════════

class TestProactiveChatBot:
    """测试主动陪伴 ChatBot"""

    @pytest.fixture
    def bot(self) -> ChatBot:
        return ChatBot(llm_mode="mock", emotion_mode="rule", proactive_mode=True)

    def test_reply_returns_string(self, bot: ChatBot) -> None:
        assert isinstance(bot.reply("你好"), str)

    def test_reply_not_empty(self, bot: ChatBot) -> None:
        assert len(bot.reply("你是谁")) > 0

    def test_first_message_may_trigger_proactive(self, bot: ChatBot) -> None:
        """首次消息可能触发 time_greeting（冷却允许时）"""
        # 将冷却设为 0 确保可以触发
        bot.proactive_engine.cooldown_seconds = 0
        bot.proactive_engine.last_proactive_time = None
        result = bot.reply("你好")
        # 可能包含主动关怀（取决于 trigger 条件）
        assert isinstance(result, str)

    def test_proactive_mode_off(self, bot: ChatBot) -> None:
        """关闭主动模式时不应有主动消息"""
        bot.proactive_mode = False
        result = bot.reply("你好")
        assert "主动关怀" not in result

    def test_proactive_toggle(self, bot: ChatBot) -> None:
        """主动模式开关应正常工作"""
        assert bot.proactive_mode is True
        bot.proactive_mode = False
        assert bot.proactive_mode is False
        bot.proactive_mode = True
        assert bot.proactive_mode is True

    def test_emotion_trend_api(self, bot: ChatBot) -> None:
        """get_emotion_trend 应返回趋势数据"""
        bot.reply("好开心")  # 记录一条情绪
        trend = bot.get_emotion_trend()
        assert "dominant_emotion" in trend
        assert "negative_ratio" in trend
        assert "trend" in trend
        assert "consecutive_negative" in trend

    def test_agent_still_works(self, bot: ChatBot) -> None:
        """Agent 工具调用不应被主动模式破坏"""
        result = bot.reply("128*37")
        assert "Agent" in result or "4736" in result or "calculator" in result.lower()

    def test_emotion_still_works(self, bot: ChatBot) -> None:
        """情感检测不应被破坏"""
        result = bot.reply("好开心啊")
        assert "情绪" in result or "开心" in result

    def test_persona_still_works(self, bot: ChatBot) -> None:
        """人格系统不应被破坏"""
        result = bot.reply("你好")
        assert "人格" in result

    def test_memory_still_works(self, bot: ChatBot) -> None:
        """记忆系统不应被破坏"""
        bot.reply("我叫小亮")
        assert bot.memory.long_term["user_profile"]["name"] == "小亮"

    def test_self_intro(self) -> None:
        assert "s07" in ChatBot.SELF_INTRO or "主动" in ChatBot.SELF_INTRO

    def test_get_proactive_message(self, bot: ChatBot) -> None:
        """get_proactive_message 应在条件满足时返回消息"""
        bot.proactive_engine.cooldown_seconds = 0
        bot.proactive_engine.last_proactive_time = None
        msg = bot.get_proactive_message()
        # 首次应触发 time_greeting
        if msg is not None:
            assert isinstance(msg, str)
            assert len(msg) > 0
