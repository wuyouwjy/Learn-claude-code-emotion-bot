"""
s05_memory_chatbot — Memory 模块

实现长期记忆系统（Long-term Memory System），包括：
  1. 短期记忆（Short-term Memory）：最近 N 轮对话上下文
  2. 长期记忆（Long-term Memory）：用户画像、情绪历史、重要事件
  3. JSON 持久化：自动保存到 storage/memory_store.json

记忆结构：
  {
    "user_profile":  {"name": "", "preferences": [], "topics": []},
    "emotion_history": [{"timestamp": "", "emotion": "", "trigger": ""}],
    "important_events": [{"timestamp": "", "event": ""}]
  }
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


# ════════════════════════════════════════════════════════════════
# Memory 类
# ════════════════════════════════════════════════════════════════

class Memory:
    """记忆管理器。

    管理短期对话上下文和长期用户信息，支持 JSON 持久化。
    在每次对话后自动更新记忆，在每次回复前检索相关记忆注入 prompt。

    Attributes:
        short_term: 短期记忆（最近 N 轮对话，每轮 {role, content}）。
        long_term: 长期记忆字典（用户画像、情绪历史、重要事件）。
        max_short_term: 短期记忆最大保留轮数。
    """

    # ── 默认存储路径 ──────────────────────────────────────────
    DEFAULT_STORAGE_PATH: str = str(
        Path(__file__).resolve().parent.parent / "storage" / "memory_store.json"
    )

    # ── 简单事实提取的关键词模式 ──────────────────────────────
    # 当用户输入匹配这些模式时，尝试提取信息存入记忆
    FACT_PATTERNS: list[tuple[str, str]] = [
        # (触发词, 记忆类别)
        ("我叫", "name"),
        ("我是", "name"),
        ("我的名字是", "name"),
        ("我喜欢", "preference"),
        ("我热爱", "preference"),
        ("我讨厌", "preference"),
        ("我在做", "topic"),
        ("我在学", "topic"),
        ("我的工作是", "topic"),
        ("我最近", "event"),
    ]

    def __init__(self, storage_path: Optional[str] = None) -> None:
        """初始化记忆管理器。

        Args:
            storage_path: JSON 存储文件路径，默认使用 storage/memory_store.json。
        """
        self.storage_path: str = storage_path or self.DEFAULT_STORAGE_PATH
        self.max_short_term: int = 10  # 保留最近 10 轮对话

        # 初始化记忆结构
        self.short_term: list[dict[str, str]] = []
        self.long_term: dict[str, Any] = {
            "user_profile": {
                "name": "",
                "preferences": [],   # 用户偏好列表
                "topics": [],        # 用户关注的话题
            },
            "emotion_history": [],   # [{timestamp, emotion, trigger}]
            "important_events": [],  # [{timestamp, event}]
        }

        # 尝试加载已有记忆
        self._load()

    # ── 短期记忆 ──────────────────────────────────────────────

    def add_short_term(self, role: str, content: str) -> None:
        """添加一条短期记忆。

        Args:
            role: "user" 或 "assistant"。
            content: 对话内容。
        """
        self.short_term.append({"role": role, "content": content})

        # 超出上限时移除最旧的
        while len(self.short_term) > self.max_short_term:
            self.short_term.pop(0)

    def get_short_term_context(self, limit: int = 6) -> str:
        """获取短期记忆的格式化上下文。

        Args:
            limit: 最多返回最近 N 条记录。

        Returns:
            str: 格式化的对话历史文本。
        """
        recent = self.short_term[-limit:] if len(self.short_term) > limit else self.short_term
        if not recent:
            return "（暂无对话历史）"

        lines: list[str] = ["【最近对话】"]
        for msg in recent:
            role_label: str = "用户" if msg["role"] == "user" else "机器人"
            lines.append(f"{role_label}：{msg['content']}")
        return "\n".join(lines)

    # ── 长期记忆检索 ──────────────────────────────────────────

    def retrieve_relevant_memory(self, text: str) -> str:
        """检索与当前输入相关的长期记忆，返回格式化的记忆上下文。

        检索策略：
          1. 检查用户输入中是否提及记忆中的偏好/话题
          2. 返回最近的情绪历史（最多 3 条）
          3. 返回重要事件（最多 3 条）
          4. 返回用户画像摘要

        Args:
            text: 用户当前输入文本。

        Returns:
            str: 格式化后的记忆上下文，可用于注入 LLM prompt。
        """
        parts: list[str] = []

        # ── 用户画像 ──────────────────────────────────────────
        profile = self.long_term.get("user_profile", {})
        profile_lines: list[str] = []
        if profile.get("name"):
            profile_lines.append(f"  - 称呼：{profile['name']}")
        if profile.get("preferences"):
            profile_lines.append(f"  - 偏好：{', '.join(profile['preferences'][-5:])}")
        if profile.get("topics"):
            profile_lines.append(f"  - 关注话题：{', '.join(profile['topics'][-5:])}")
        if profile_lines:
            parts.append("【用户画像】\n" + "\n".join(profile_lines))

        # ── 情绪历史（最近 3 条）──────────────────────────────
        emotion_history = self.long_term.get("emotion_history", [])
        if emotion_history:
            recent_emotions = emotion_history[-3:]
            emo_lines = [f"  - {e['timestamp']} | {e['emotion']} | {e['trigger']}" for e in recent_emotions]
            parts.append("【近期情绪轨迹】\n" + "\n".join(emo_lines))

        # ── 重要事件（最近 3 条）───────────────────────────────
        events = self.long_term.get("important_events", [])
        if events:
            recent_events = events[-3:]
            evt_lines = [f"  - {e['timestamp']} | {e['event']}" for e in recent_events]
            parts.append("【重要事件】\n" + "\n".join(evt_lines))

        if not parts:
            return "（暂无用户记忆，这是初次对话）"

        return "\n\n".join(parts)

    # ── 长期记忆更新 ──────────────────────────────────────────

    def update_memory(self, user_text: str, emotion: str) -> None:
        """根据用户输入和检测到的情感，更新长期记忆。

        会自动提取：
          - 用户姓名/称呼
          - 偏好和兴趣
          - 关注话题
          - 重要事件
          - 情绪历史

        Args:
            user_text: 用户输入的原始文本。
            emotion: 检测到的情感标签。
        """
        self._extract_facts(user_text)
        self._record_emotion(emotion, user_text)
        self._save()

    def _extract_facts(self, text: str) -> None:
        """从用户输入中提取事实信息并存入用户画像。

        使用简单模式匹配（非 LLM），提取姓名、偏好、话题等。

        Args:
            text: 用户输入文本。
        """
        profile = self.long_term["user_profile"]

        for pattern, category in self.FACT_PATTERNS:
            if pattern in text:
                # 提取 pattern 之后的内容（截取到标点或结尾）
                idx = text.find(pattern) + len(pattern)
                extracted = text[idx:].strip()
                # 截断到常见标点
                for punct in ["，", "。", "！", "？", ",", ".", "!", "?", "；", ";"]:
                    p_idx = extracted.find(punct)
                    if p_idx > 0:
                        extracted = extracted[:p_idx]
                        break
                extracted = extracted.strip()[:50]  # 最多 50 字符

                if not extracted:
                    continue

                if category == "name":
                    profile["name"] = extracted
                elif category == "preference":
                    if extracted not in profile["preferences"]:
                        profile["preferences"].append(extracted)
                elif category == "topic":
                    if extracted not in profile["topics"]:
                        profile["topics"].append(extracted)
                elif category == "event":
                    self.long_term["important_events"].append({
                        "timestamp": self._now(),
                        "event": extracted,
                    })

        # 去重 + 限制最大数量
        profile["preferences"] = list(dict.fromkeys(profile["preferences"]))[-10:]
        profile["topics"] = list(dict.fromkeys(profile["topics"]))[-10:]
        self.long_term["important_events"] = self.long_term["important_events"][-20:]

    def _record_emotion(self, emotion: str, trigger: str) -> None:
        """记录一条情绪历史。

        Args:
            emotion: 情感标签。
            trigger: 触发该情绪的用户输入（截断到 30 字符）。
        """
        self.long_term["emotion_history"].append({
            "timestamp": self._now(),
            "emotion": emotion,
            "trigger": trigger[:30],
        })
        # 只保留最近 50 条
        self.long_term["emotion_history"] = self.long_term["emotion_history"][-50:]

    # ── 持久化 ────────────────────────────────────────────────

    def _save(self) -> None:
        """将长期记忆持久化到 JSON 文件。"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(self.long_term, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[警告] 记忆保存失败: {e}")

    def _load(self) -> None:
        """从 JSON 文件加载长期记忆。"""
        if not os.path.exists(self.storage_path):
            return
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # 合并加载的数据，保留默认结构作为兜底
            if "user_profile" in data:
                self.long_term["user_profile"].update(data["user_profile"])
            if "emotion_history" in data:
                self.long_term["emotion_history"] = data["emotion_history"]
            if "important_events" in data:
                self.long_term["important_events"] = data["important_events"]
        except Exception as e:
            print(f"[警告] 记忆加载失败: {e}")

    # ── 管理方法 ──────────────────────────────────────────────

    def clear(self) -> None:
        """清空所有记忆（短期 + 长期）。"""
        self.short_term = []
        self.long_term = {
            "user_profile": {"name": "", "preferences": [], "topics": []},
            "emotion_history": [],
            "important_events": [],
        }
        self._save()

    def summary(self) -> str:
        """返回记忆摘要（用于展示给用户）。

        Returns:
            str: 可读的记忆摘要。
        """
        profile = self.long_term["user_profile"]
        parts: list[str] = []

        if profile.get("name"):
            parts.append(f"称呼：{profile['name']}")
        if profile.get("preferences"):
            parts.append(f"偏好：{', '.join(profile['preferences'])}")
        if profile.get("topics"):
            parts.append(f"话题：{', '.join(profile['topics'])}")

        emotion_count = len(self.long_term.get("emotion_history", []))
        event_count = len(self.long_term.get("important_events", []))
        short_count = len(self.short_term)

        parts.append(f"情绪记录：{emotion_count} 条")
        parts.append(f"重要事件：{event_count} 条")
        parts.append(f"短期对话：{short_count} 轮")

        return "\n".join(parts)

    @staticmethod
    def _now() -> str:
        """获取当前时间字符串。"""
        return datetime.now().strftime("%Y-%m-%d %H:%M")
