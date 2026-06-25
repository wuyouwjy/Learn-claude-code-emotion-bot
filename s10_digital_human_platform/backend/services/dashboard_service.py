"""s10 后端 — Dashboard 服务（聚合所有模块的数据）"""
from __future__ import annotations

from services.context import get_chatbot, get_uptime, increment_api_calls
from services.emotion_service import get_emotion_stats
from services.memory_service import get_memory_summary
from services.planner_service import get_planner_status


# s09 工具列表（与 workflow.py 中 ACTION_TO_TOOL 一致）
TOOLS = [
    {"name": "search", "label": "搜索工具", "description": "搜索和检索信息", "icon": "SearchOutlined"},
    {"name": "analyze", "label": "分析工具", "description": "结构化分析数据", "icon": "BarChartOutlined"},
    {"name": "calculate", "label": "计算工具", "description": "执行数值计算", "icon": "CalculatorOutlined"},
    {"name": "summarize", "label": "总结工具", "description": "归纳总结内容", "icon": "FileTextOutlined"},
    {"name": "compare", "label": "对比工具", "description": "多维度对比分析", "icon": "SwapOutlined"},
    {"name": "plan", "label": "计划工具", "description": "制定执行计划", "icon": "ScheduleOutlined"},
    {"name": "memory", "label": "记忆工具", "description": "读写长期记忆", "icon": "DatabaseOutlined"},
]

# 模拟工具调用计数
_tool_call_counts: dict[str, int] = {t["name"]: 0 for t in TOOLS}


def record_tool_call(tool_name: str) -> None:
    """记录一次工具调用。"""
    if tool_name in _tool_call_counts:
        _tool_call_counts[tool_name] += 1


def get_dashboard_data() -> dict:
    """获取 Dashboard 聚合数据。"""
    increment_api_calls()
    bot = get_chatbot()
    mem = get_memory_summary()
    emo = get_emotion_stats()
    plan = get_planner_status()
    p = bot.current_persona

    # 更新各工具的调用次数（从 agent 的 workflow 执行日志推算）
    tool_stats = []
    total_calls = 0
    for t in TOOLS:
        count = _tool_call_counts.get(t["name"], 0)
        total_calls += count
        tool_stats.append({**t, "call_count": count})

    return {
        "current_persona": p.name,
        "current_persona_emoji": p.emoji,
        "current_emotion": emo.get("dominant", "neutral"),
        "memory_count": mem["emotion_history_count"],
        "llm_mode": bot.llm.mode,
        "capabilities": {
            "emotion": True,
            "persona": True,
            "memory": True,
            "agent": True,
            "planner": True,
            "multimodal": True,
        },
        "total_chats": bot.multimodal.stats.get("text_inputs", 0),
        "total_plans": plan.get("history_count", 0),
        "total_emotions_recorded": emo.get("total_records", 0),
        "active_tasks": plan.get("active_tasks", 0),
        "tools": tool_stats,
        "tool_call_count": total_calls,
    }


def get_system_stats() -> dict:
    """获取系统监控数据。"""
    mem = get_memory_summary()
    emo = get_emotion_stats()
    plan = get_planner_status()
    bot = get_chatbot()

    return {
        "api_calls": 0,  # 由 context 模块管理
        "memory_count": (
            mem["emotion_history_count"]
            + mem["important_events_count"]
            + mem["short_term_count"]
        ),
        "emotion_records": emo.get("total_records", 0),
        "plan_count": plan.get("history_count", 0),
        "chat_count": bot.multimodal.stats.get("text_inputs", 0),
        "uptime_seconds": get_uptime(),
    }
