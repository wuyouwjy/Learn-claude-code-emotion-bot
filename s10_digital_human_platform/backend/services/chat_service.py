"""s10 后端 — Chat 服务（封装 s09 chatbot 能力）"""
from __future__ import annotations

from typing import Any

from services.context import get_chatbot, increment_api_calls


def chat_text(message: str) -> dict[str, Any]:
    """普通文本对话。"""
    increment_api_calls()
    bot = get_chatbot()
    result = bot.chat_text(message)
    return {
        "text_response": result.get("text_response", ""),
        "emotion": result.get("emotion", "neutral"),
        "persona_name": result.get("persona_name", ""),
        "modality": result.get("modality", "text"),
        "plan": None,
    }


def chat_with_plan(task: str, auto_execute: bool = True) -> dict[str, Any]:
    """规划式对话。"""
    increment_api_calls()
    bot = get_chatbot()
    result = bot.chat_with_plan(task, auto_execute=auto_execute)
    return {
        "task_id": result.get("task_id", ""),
        "plan": result.get("plan", {}),
        "completed": result.get("completed", False),
        "plan_version": result.get("plan_version", 1),
        "revision_count": result.get("revision_count", 0),
        "results": result.get("results", {}),
        "summary": result.get("summary", ""),
        "log": result.get("log", []),
        "persona_name": result.get("persona_name", ""),
        "stats": result.get("stats", {}),
    }


def set_persona(name: str) -> bool:
    """切换人格。"""
    bot = get_chatbot()
    return bot.set_persona(name)


def get_persona_list() -> list[dict[str, str]]:
    """获取人格列表。"""
    bot = get_chatbot()
    return [{"name": p.name, "emoji": p.emoji, "style": p.style} for p in bot.list_personas()]


def set_llm_mode(mode: str) -> bool:
    """切换 LLM 模式。"""
    bot = get_chatbot()
    if mode == "api":
        return bot.switch_to_api()
    elif mode == "mock":
        bot.llm.mode = "mock"
        return True
    return False


def get_persona():
    """获取当前人格。"""
    bot = get_chatbot()
    p = bot.current_persona
    return {"name": p.name, "emoji": p.emoji, "style": p.style}
