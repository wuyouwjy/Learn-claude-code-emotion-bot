"""s10 后端 schemas — Dashboard 相关"""
from pydantic import BaseModel, Field
from typing import Any


class DashboardResponse(BaseModel):
    """Dashboard 聚合数据。"""
    # 系统状态
    current_persona: str
    current_persona_emoji: str
    current_emotion: str
    memory_count: int
    llm_mode: str

    # 能力状态
    capabilities: dict[str, bool]  # emotion/persona/memory/agent/planner/multimodal → enabled

    # 统计
    total_chats: int
    total_plans: int
    total_emotions_recorded: int
    active_tasks: int

    # 工具统计
    tools: list[dict[str, Any]]
    tool_call_count: int


class SystemStatsResponse(BaseModel):
    """系统监控统计。"""
    api_calls: int
    memory_count: int
    emotion_records: int
    plan_count: int
    chat_count: int
    uptime_seconds: float
