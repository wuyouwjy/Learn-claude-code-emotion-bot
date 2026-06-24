"""
s05_memory_chatbot — 单元测试

测试 Memory 系统（短期/长期记忆、持久化、检索）、
以及 Memory + Emotion + Persona 增强 ChatBot。
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from memory import Memory
from memory_chatbot import ChatBot
from memory_emotion_detector import EmotionDetector
from memory_persona import Persona, PersonaSelector, PresetPersonas


# ════════════════════════════════════════════════════════════════
# Memory — 初始化与结构
# ════════════════════════════════════════════════════════════════

class TestMemoryInit:
    """测试 Memory 初始化"""

    def test_default_structure(self) -> None:
        """默认初始化应有完整结构"""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        try:
            mem = Memory(storage_path=tmp_path)
            assert "user_profile" in mem.long_term
            assert "emotion_history" in mem.long_term
            assert "important_events" in mem.long_term
            assert mem.long_term["user_profile"]["name"] == ""
            assert mem.long_term["user_profile"]["preferences"] == []
            assert mem.short_term == []
        finally:
            os.unlink(tmp_path)

    def test_max_short_term_default(self) -> None:
        """默认短期记忆上限为 10"""
        mem = Memory()
        assert mem.max_short_term == 10


# ════════════════════════════════════════════════════════════════
# Memory — 短期记忆
# ════════════════════════════════════════════════════════════════

class TestMemoryShortTerm:
    """测试短期记忆"""

    @pytest.fixture
    def mem(self) -> Memory:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        m = Memory(storage_path=tmp_path)
        yield m
        os.unlink(tmp_path)

    def test_add_short_term(self, mem: Memory) -> None:
        """添加短期记忆后应存储在列表中"""
        mem.add_short_term("user", "你好")
        assert len(mem.short_term) == 1
        assert mem.short_term[0] == {"role": "user", "content": "你好"}

    def test_short_term_context_empty(self, mem: Memory) -> None:
        """空记忆应返回占位文本"""
        ctx = mem.get_short_term_context()
        assert "暂无" in ctx

    def test_short_term_context_has_content(self, mem: Memory) -> None:
        """有记忆时应包含对话内容"""
        mem.add_short_term("user", "你好")
        mem.add_short_term("assistant", "你好呀！")
        ctx = mem.get_short_term_context()
        assert "你好" in ctx
        assert "你好呀" in ctx

    def test_short_term_limit(self, mem: Memory) -> None:
        """超出上限时旧记录应被移除"""
        mem.max_short_term = 3
        for i in range(5):
            mem.add_short_term("user", f"消息{i}")
        assert len(mem.short_term) == 3
        # 最旧的应该被删了
        contents = [m["content"] for m in mem.short_term]
        assert "消息0" not in contents
        assert "消息4" in contents

    def test_get_short_term_context_limit(self, mem: Memory) -> None:
        """limit 参数应限制返回条数"""
        for i in range(6):
            mem.add_short_term("user", f"消息{i}")
        ctx = mem.get_short_term_context(limit=3)
        # 验证只返回了最近 3 条
        assert "消息3" in ctx
        assert "消息5" in ctx
        assert "消息0" not in ctx


# ════════════════════════════════════════════════════════════════
# Memory — 长期记忆更新
# ════════════════════════════════════════════════════════════════

class TestMemoryLongTermUpdate:
    """测试长期记忆更新"""

    @pytest.fixture
    def mem(self) -> Memory:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        m = Memory(storage_path=tmp_path)
        yield m
        os.unlink(tmp_path)

    def test_extract_name(self, mem: Memory) -> None:
        """「我叫XX」应提取用户名"""
        mem.update_memory("我叫小明", "neutral")
        assert mem.long_term["user_profile"]["name"] == "小明"

    def test_extract_preference(self, mem: Memory) -> None:
        """「我喜欢XX」应提取偏好"""
        mem.update_memory("我喜欢数学", "happy")
        assert "数学" in mem.long_term["user_profile"]["preferences"]

    def test_extract_topic(self, mem: Memory) -> None:
        """「我在做XX」应提取话题"""
        mem.update_memory("我在做情感机器人项目", "neutral")
        assert "情感机器人项目" in mem.long_term["user_profile"]["topics"]

    def test_extract_event(self, mem: Memory) -> None:
        """「我最近XX」应提取事件"""
        mem.update_memory("我最近在准备面试", "anxious")
        events = mem.long_term["important_events"]
        assert len(events) == 1
        assert "准备面试" in events[0]["event"]

    def test_record_emotion(self, mem: Memory) -> None:
        """应记录情绪历史"""
        mem.update_memory("今天很开心", "happy")
        assert len(mem.long_term["emotion_history"]) == 1
        assert mem.long_term["emotion_history"][0]["emotion"] == "happy"

    def test_preference_dedup(self, mem: Memory) -> None:
        """偏好应去重"""
        mem.update_memory("我喜欢数学", "neutral")
        mem.update_memory("我喜欢数学", "neutral")
        prefs = mem.long_term["user_profile"]["preferences"]
        assert prefs.count("数学") == 1

    def test_multiple_updates(self, mem: Memory) -> None:
        """多次更新应累积记忆"""
        mem.update_memory("我叫小红", "neutral")
        mem.update_memory("我喜欢编程", "happy")
        mem.update_memory("我在学 Python", "excited")
        assert mem.long_term["user_profile"]["name"] == "小红"
        assert "编程" in mem.long_term["user_profile"]["preferences"]
        assert "Python" in mem.long_term["user_profile"]["topics"]
        assert len(mem.long_term["emotion_history"]) == 3


# ════════════════════════════════════════════════════════════════
# Memory — 检索
# ════════════════════════════════════════════════════════════════

class TestMemoryRetrieval:
    """测试记忆检索"""

    @pytest.fixture
    def mem(self) -> Memory:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        m = Memory(storage_path=tmp_path)
        # 预填一些记忆
        m.update_memory("我叫小明", "neutral")
        m.update_memory("我喜欢编程", "happy")
        m.update_memory("我最近在准备考试", "anxious")
        yield m
        os.unlink(tmp_path)

    def test_retrieve_empty(self) -> None:
        """全新记忆应返回占位文本"""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        try:
            mem = Memory(storage_path=tmp_path)
            result = mem.retrieve_relevant_memory("你好")
            assert "暂无" in result
        finally:
            os.unlink(tmp_path)

    def test_retrieve_has_profile(self, mem: Memory) -> None:
        """有画像时应包含用户画像"""
        result = mem.retrieve_relevant_memory("你好")
        assert "小明" in result
        assert "编程" in result

    def test_retrieve_has_emotion_history(self, mem: Memory) -> None:
        """有情绪记录时应包含情绪历史"""
        result = mem.retrieve_relevant_memory("你好")
        assert "情绪轨迹" in result or "emotion" in result.lower()

    def test_retrieve_has_events(self, mem: Memory) -> None:
        """有事件时应包含重要事件"""
        result = mem.retrieve_relevant_memory("你好")
        assert "准备考试" in result


# ════════════════════════════════════════════════════════════════
# Memory — 持久化
# ════════════════════════════════════════════════════════════════

class TestMemoryPersistence:
    """测试记忆 JSON 持久化"""

    def test_save_and_load(self) -> None:
        """记忆应能保存并重新加载"""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        try:
            mem1 = Memory(storage_path=tmp_path)
            mem1.update_memory("我叫张三", "neutral")
            mem1.update_memory("我喜欢跑步", "happy")

            # 新建实例加载同一文件
            mem2 = Memory(storage_path=tmp_path)
            assert mem2.long_term["user_profile"]["name"] == "张三"
            assert "跑步" in mem2.long_term["user_profile"]["preferences"]
        finally:
            os.unlink(tmp_path)

    def test_json_file_created(self) -> None:
        """update_memory 后应创建 JSON 文件"""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        try:
            mem = Memory(storage_path=tmp_path)
            mem.update_memory("测试", "neutral")
            assert os.path.exists(tmp_path)
            with open(tmp_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert "user_profile" in data
        finally:
            os.unlink(tmp_path)

    def test_clear_memory(self) -> None:
        """clear 应清空并持久化空状态"""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        try:
            mem = Memory(storage_path=tmp_path)
            mem.update_memory("我叫李四", "neutral")
            mem.clear()
            assert mem.long_term["user_profile"]["name"] == ""
            assert len(mem.long_term["emotion_history"]) == 0
            assert mem.short_term == []
        finally:
            os.unlink(tmp_path)


# ════════════════════════════════════════════════════════════════
# Memory ChatBot 测试
# ════════════════════════════════════════════════════════════════

class TestMemoryChatBot:
    """测试记忆增强 ChatBot"""

    @pytest.fixture
    def bot(self) -> ChatBot:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            tmp_path = f.name
        b = ChatBot(llm_mode="mock", emotion_mode="rule", storage_path=tmp_path)
        yield b
        os.unlink(tmp_path)

    def test_reply_returns_string(self, bot: ChatBot) -> None:
        """reply 应返回字符串"""
        result = bot.reply("你好")
        assert isinstance(result, str)

    def test_reply_not_empty(self, bot: ChatBot) -> None:
        """reply 不应返回空字符串"""
        result = bot.reply("你是谁")
        assert len(result) > 0

    def test_reply_contains_persona_tag(self, bot: ChatBot) -> None:
        """回复应包含人格标签"""
        result = bot.reply("你好")
        assert "人格：" in result

    def test_reply_updates_memory(self, bot: ChatBot) -> None:
        """对话后应更新记忆"""
        bot.reply("我叫小明")
        bot.reply("我喜欢编程")
        assert bot.memory.long_term["user_profile"]["name"] == "小明"
        assert "编程" in bot.memory.long_term["user_profile"]["preferences"]

    def test_reply_updates_short_term(self, bot: ChatBot) -> None:
        """对话后应更新短期记忆"""
        bot.reply("你好")
        assert len(bot.memory.short_term) >= 2  # user + assistant

    def test_reply_updates_emotion_history(self, bot: ChatBot) -> None:
        """对话后应记录情绪"""
        bot.reply("好开心啊")
        emotions = [e["emotion"] for e in bot.memory.long_term["emotion_history"]]
        assert "happy" in emotions

    def test_memory_retrieved_in_prompt(self, bot: ChatBot) -> None:
        """记忆应被注入到 system prompt 中（验证 prompt 非空且包含用户画像区域）"""
        # 先存入记忆
        bot.reply("我叫小明")
        bot.reply("我喜欢编程")
        # 再对话
        result = bot.reply("你还记得我吗")
        # mock 模式下 prompt 信息会出现在回复中
        # 验证 System Prompt 部分存在（记忆上下文包含"用户画像"区域标记）
        assert "System Prompt" in result
        # 验证记忆已被存储
        assert bot.memory.long_term["user_profile"]["name"] == "小明"
        assert "编程" in bot.memory.long_term["user_profile"]["preferences"]

    def test_empty_input(self, bot: ChatBot) -> None:
        """空输入应返回提示"""
        result = bot.reply("")
        assert len(result) > 0
        assert "记忆" in result or "说" in result

    def test_clear_memory(self, bot: ChatBot) -> None:
        """清空记忆后应恢复初始状态"""
        bot.reply("我叫测试")
        bot.clear_memory()
        assert bot.memory.long_term["user_profile"]["name"] == ""
        assert len(bot.memory.short_term) == 0

    def test_get_memory_summary(self, bot: ChatBot) -> None:
        """记忆摘要应包含有用信息"""
        bot.reply("我叫小明")
        summary = bot.get_memory_summary()
        assert "小明" in summary
        assert "情绪记录" in summary or "条" in summary

    def test_self_intro(self) -> None:
        """SELF_INTRO 应包含 s05 信息"""
        assert "s05" in ChatBot.SELF_INTRO or "记忆" in ChatBot.SELF_INTRO

    def test_switch_to_api(self) -> None:
        """switch_to_api 方法应存在"""
        bot = ChatBot(llm_mode="mock")
        assert callable(bot.switch_to_api)
