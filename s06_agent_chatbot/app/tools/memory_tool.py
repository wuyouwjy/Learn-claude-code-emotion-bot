"""
s06_agent_chatbot — Memory Tool

允许 Agent 查询和操作用户记忆系统。
提供 read/write/clear/summary 四种操作。
"""

from typing import Any, Optional


class MemoryTool:
    """记忆查询与操作工具。

    使 Agent 能够访问 Memory 系统，支持：
      - 查询用户画像
      - 读取情绪历史
      - 列出重要事件
      - 查看记忆摘要
    """

    name: str = "memory"
    description: str = "记忆工具：查询用户记忆信息，包括画像、情绪历史、重要事件"

    # 触发关键词
    TRIGGER_KEYWORDS: list[str] = [
        "我的记忆", "记忆摘要", "你记得", "还记得",
        "我的画像", "我的资料", "关于我的", "个人信息",
        "我之前", "以前我说", "我告诉过你",
        "memory", "remember",
    ]

    @classmethod
    def match(cls, text: str) -> bool:
        """判断用户输入是否应触发记忆查询。

        Args:
            text: 用户输入文本。

        Returns:
            bool: 是否匹配记忆查询意图。
        """
        text_lower = text.lower()
        return any(kw in text_lower for kw in cls.TRIGGER_KEYWORDS)

    @classmethod
    def execute(cls, query: str, memory: Any) -> str:
        """执行记忆查询。

        Args:
            query: 用户查询文本。
            memory: Memory 实例（来自 ChatBot）。

        Returns:
            str: 格式化的记忆查询结果。
        """
        if memory is None:
            return "[记忆工具] 记忆系统不可用"

        query_lower = query.lower()

        # ── 用户画像 ──────────────────────────────────────────
        if any(w in query_lower for w in ["画像", "资料", "信息", "关于我", "个人信息"]):
            profile = memory.long_term.get("user_profile", {})
            lines = ["📋 用户画像："]
            if profile.get("name"):
                lines.append(f"  - 称呼：{profile['name']}")
            else:
                lines.append("  - 称呼：未设置")
            if profile.get("preferences"):
                lines.append(f"  - 偏好：{', '.join(profile['preferences'])}")
            if profile.get("topics"):
                lines.append(f"  - 话题：{', '.join(profile['topics'])}")
            return "\n".join(lines)

        # ── 情绪历史 ──────────────────────────────────────────
        if any(w in query_lower for w in ["情绪", "心情", "emotion", "感受"]):
            history = memory.long_term.get("emotion_history", [])
            if not history:
                return "📊 暂无情绪记录"
            recent = history[-5:]
            lines = [f"📊 最近情绪记录（共 {len(history)} 条）："]
            for e in recent:
                lines.append(f"  - {e['timestamp']} | {e['emotion']} | {e['trigger']}")
            return "\n".join(lines)

        # ── 重要事件 ──────────────────────────────────────────
        if any(w in query_lower for w in ["事件", "重要", "event", "记录"]):
            events = memory.long_term.get("important_events", [])
            if not events:
                return "📌 暂无重要事件"
            lines = [f"📌 重要事件（共 {len(events)} 条）："]
            for e in events[-5:]:
                lines.append(f"  - {e['timestamp']} | {e['event']}")
            return "\n".join(lines)

        # ── 默认：记忆摘要 ────────────────────────────────────
        return f"📚 记忆摘要：\n{memory.summary()}"
