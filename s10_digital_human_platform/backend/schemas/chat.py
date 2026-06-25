"""s10 后端 schemas — Chat 相关 Pydantic 模型"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """聊天请求。"""
    message: str = Field(..., description="用户消息文本", min_length=1)
    mode: str = Field(default="chat", description="对话模式：chat / plan")


class ChatResponse(BaseModel):
    """聊天响应。"""
    text_response: str = Field(..., description="机器人回复文本")
    emotion: str = Field(default="neutral", description="检测到的情绪")
    persona_name: str = Field(default="", description="当前人格名称")
    modality: str = Field(default="text", description="交互模态")
    plan: Optional[dict[str, Any]] = Field(default=None, description="计划详情（plan 模式）")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class PlanRequest(BaseModel):
    """规划请求。"""
    task: str = Field(..., description="任务描述", min_length=1)
    auto_execute: bool = Field(default=True, description="是否自动执行计划")


class PlanResponse(BaseModel):
    """规划响应。"""
    task_id: str
    plan: dict[str, Any]
    completed: bool
    plan_version: int
    revision_count: int
    results: dict[int, str]
    summary: str
    log: list[str]
    persona_name: str
    stats: dict[str, Any]
