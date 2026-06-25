"""s10 后端 — Memory 服务"""
from __future__ import annotations

from services.context import get_chatbot


def get_memory_summary() -> dict:
    """获取记忆摘要。"""
    bot = get_chatbot()
    profile = bot.memory.long_term.get("user_profile", {})
    return {
        "user_profile": {
            "name": profile.get("name", ""),
            "preferences": profile.get("preferences", []),
            "topics": profile.get("topics", []),
        },
        "emotion_history_count": len(bot.memory.long_term.get("emotion_history", [])),
        "important_events_count": len(bot.memory.long_term.get("important_events", [])),
        "plan_history_count": len(bot.memory.long_term.get("plan_history", [])),
        "short_term_count": len(bot.memory.short_term),
        "summary_text": bot.memory.summary(),
    }


def search_memory(query: str) -> dict:
    """搜索记忆。"""
    bot = get_chatbot()
    return {
        "query": query,
        "relevant": bot.memory.retrieve_relevant_memory(query),
        "short_term": bot.memory.get_short_term_context(limit=10),
    }


def clear_memory() -> dict:
    """清空记忆。"""
    bot = get_chatbot()
    bot.memory.clear()
    return {"success": True, "message": "记忆已清空"}
