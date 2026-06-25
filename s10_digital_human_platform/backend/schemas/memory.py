"""s10 后端 schemas — Memory 相关"""
from pydantic import BaseModel, Field
from typing import Any, Optional


class MemoryProfileResponse(BaseModel):
    """用户画像响应。"""
    name: str
    preferences: list[str]
    topics: list[str]


class MemorySummaryResponse(BaseModel):
    """记忆摘要响应。"""
    user_profile: MemoryProfileResponse
    emotion_history_count: int
    important_events_count: int
    plan_history_count: int
    short_term_count: int
    summary_text: str


class MemoryClearResponse(BaseModel):
    """清空记忆响应。"""
    success: bool
    message: str
