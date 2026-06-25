"""s10 后端 — Planner 服务"""
from __future__ import annotations

from services.context import get_chatbot


def get_planner_status() -> dict:
    """获取规划引擎状态。"""
    bot = get_chatbot()
    stats = bot.agent.get_stats()
    current_plan = None
    cp = bot.agent.get_current_plan()
    if cp:
        current_plan = cp.to_dict()
    return {
        "active_tasks": stats.get("total", 0),
        "completed_tasks": stats.get("completed", 0),
        "failed_tasks": stats.get("failed", 0),
        "history_count": stats.get("history", 0),
        "current_plan": current_plan,
        "current_task_progress": bot.agent.get_task_progress(),
    }
