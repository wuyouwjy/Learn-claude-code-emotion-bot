"""
s07_proactive_chatbot — Memory Tool（记忆查询工具）
"""

from typing import Any


class MemoryTool:
    name = "memory"
    description = "记忆工具：查询用户记忆信息"

    TRIGGER_KEYWORDS = ["我的记忆", "记忆摘要", "你记得", "还记得", "我的画像",
                        "我的资料", "关于我的", "我之前", "以前我说", "memory", "remember"]

    @classmethod
    def match(cls, text: str) -> bool:
        return any(kw in text.lower() for kw in cls.TRIGGER_KEYWORDS)

    @classmethod
    def execute(cls, query: str, memory: Any) -> str:
        if memory is None: return "[记忆工具] 记忆系统不可用"
        q = query.lower()
        profile = memory.long_term.get("user_profile", {})
        if any(w in q for w in ["画像", "资料", "信息", "关于我"]):
            lines = ["📋 用户画像："]
            lines.append(f"  - 称呼：{profile.get('name', '未设置')}")
            if profile.get("preferences"): lines.append(f"  - 偏好：{', '.join(profile['preferences'])}")
            if profile.get("topics"): lines.append(f"  - 话题：{', '.join(profile['topics'])}")
            return "\n".join(lines)
        if any(w in q for w in ["情绪", "心情", "emotion"]):
            h = memory.long_term.get("emotion_history", [])
            if not h: return "📊 暂无情绪记录"
            return "📊 最近情绪：\n" + "\n".join(
                f"  - {e['timestamp']} | {e['emotion']} | {e['trigger']}" for e in h[-5:]
            )
        if any(w in q for w in ["事件", "重要", "event"]):
            ev = memory.long_term.get("important_events", [])
            if not ev: return "📌 暂无重要事件"
            return "📌 重要事件：\n" + "\n".join(
                f"  - {e['timestamp']} | {e['event']}" for e in ev[-5:]
            )
        return f"📚 记忆摘要：\n{memory.summary()}"
