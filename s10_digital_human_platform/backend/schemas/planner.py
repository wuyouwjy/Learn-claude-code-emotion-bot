"""s10 后端 schemas — Planner 相关"""
from pydantic import BaseModel, Field
from typing import Any, Optional


class PlannerStatusResponse(BaseModel):
    """规划引擎状态。"""
    active_tasks: int
    completed_tasks: int
    failed_tasks: int
    history_count: int
    current_plan: Optional[dict[str, Any]] = None
    current_task_progress: str = ""
