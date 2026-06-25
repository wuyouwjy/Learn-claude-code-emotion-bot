"""
s09_planner_agent — TaskManager 模块（任务管理器）

核心职责：
  - 管理任务状态（pending → running → completed / failed）
  - 跟踪任务执行进度
  - 保存执行结果
  - 支持任务查询和统计

任务状态流转：
    pending ──→ running ──→ completed
                   └────→ failed ──→ pending（重试）
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional


class TaskStatus(str, Enum):
    """任务整体状态。"""
    PENDING = "pending"        # 等待执行
    RUNNING = "running"        # 执行中
    COMPLETED = "completed"    # 全部完成
    FAILED = "failed"          # 执行失败
    CANCELLED = "cancelled"    # 已取消


@dataclass
class TaskStepResult:
    """单个步骤的执行结果。

    Attributes:
        step_number: 步骤编号。
        status: 步骤执行状态。
        result: 执行结果文本。
        error: 错误信息（如果有）。
        started_at: 开始执行时间。
        completed_at: 完成时间。
        retries: 重试次数。
    """
    step_number: int
    status: str = "pending"
    result: Optional[str] = None
    error: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    retries: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "step_number": self.step_number,
            "status": self.status,
            "result": self.result,
            "error": self.error,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "retries": self.retries,
        }


@dataclass
class Task:
    """一个完整的任务实例。

    Attributes:
        task_id: 任务唯一标识。
        description: 任务描述。
        status: 当前状态。
        step_results: 各步骤的执行结果映射（step_number → TaskStepResult）。
        total_steps: 总步骤数。
        completed_steps: 已完成步骤数。
        created_at: 创建时间。
        updated_at: 最后更新时间。
        metadata: 附加元数据。
    """
    task_id: str
    description: str
    status: str = "pending"
    step_results: dict[int, TaskStepResult] = field(default_factory=dict)
    total_steps: int = 0
    completed_steps: int = 0
    created_at: str = ""
    updated_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "description": self.description,
            "status": self.status,
            "step_results": {str(k): v.to_dict() for k, v in self.step_results.items()},
            "total_steps": self.total_steps,
            "completed_steps": self.completed_steps,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "metadata": self.metadata,
        }

    @property
    def progress(self) -> float:
        """执行进度（0.0 ~ 1.0）。"""
        if self.total_steps == 0:
            return 0.0
        return self.completed_steps / self.total_steps

    @property
    def progress_percent(self) -> str:
        """进度百分比字符串。"""
        return f"{self.progress:.0%}"


class TaskManager:
    """任务管理器。

    负责管理所有任务的生命周期：
      - 创建任务、注册步骤
      - 更新步骤状态
      - 跟踪整体进度
      - 查询任务历史和统计

    使用方式：
        tm = TaskManager()
        task = tm.create_task("帮我制定学习计划")
        tm.update_step(task.task_id, 1, "completed", result="找到了相关资源")
        print(tm.get_progress(task.task_id))  # "50%"
    """

    def __init__(self) -> None:
        """初始化任务管理器。"""
        # 任务存储：task_id → Task
        self._tasks: dict[str, Task] = {}
        # 任务计数器（用于生成 task_id）
        self._counter: int = 0
        # 任务历史（用于追溯，保存已完成的 Task）
        self._history: list[Task] = []

    # ── 核心 API ──────────────────────────────────────────────────

    def create_task(
        self,
        description: str,
        total_steps: int = 0,
        metadata: Optional[dict[str, Any]] = None,
    ) -> Task:
        """创建一个新任务。

        Args:
            description: 任务描述（用户原始输入）。
            total_steps: 计划中的总步骤数。
            metadata: 附加元数据。

        Returns:
            Task: 新创建的任务对象。
        """
        self._counter += 1
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        task = Task(
            task_id=f"task_{self._counter:04d}",
            description=description,
            status=TaskStatus.PENDING.value,
            total_steps=total_steps,
            created_at=now,
            updated_at=now,
            metadata=metadata or {},
        )
        self._tasks[task.task_id] = task
        return task

    def start_task(self, task_id: str) -> bool:
        """将任务标记为执行中。

        Args:
            task_id: 任务 ID。

        Returns:
            bool: 是否成功。
        """
        task = self._tasks.get(task_id)
        if task is None:
            return False
        if task.status != TaskStatus.PENDING.value:
            return False
        task.status = TaskStatus.RUNNING.value
        task.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return True

    def update_step(
        self,
        task_id: str,
        step_number: int,
        status: str,
        result: Optional[str] = None,
        error: Optional[str] = None,
    ) -> bool:
        """更新某个步骤的执行状态。

        Args:
            task_id: 任务 ID。
            step_number: 步骤编号。
            status: 新状态（pending/running/completed/failed/skipped）。
            result: 执行结果。
            error: 错误信息。

        Returns:
            bool: 是否更新成功。
        """
        task = self._tasks.get(task_id)
        if task is None:
            return False

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if step_number in task.step_results:
            # 更新已有结果
            sr = task.step_results[step_number]
            old_status = sr.status
            sr.status = status
            if result is not None:
                sr.result = result
            if error is not None:
                sr.error = error
            sr.completed_at = now

            # 统计重试
            if old_status == "failed" and status == "running":
                sr.retries += 1
        else:
            # 创建新结果
            task.step_results[step_number] = TaskStepResult(
                step_number=step_number,
                status=status,
                result=result,
                error=error,
                started_at=now if status == "running" else None,
                completed_at=now if status in ("completed", "failed") else None,
            )

        # 更新完成计数
        task.completed_steps = sum(
            1 for sr in task.step_results.values()
            if sr.status in ("completed", "skipped")
        )
        task.updated_at = now

        # 检查是否全部完成
        if task.completed_steps >= task.total_steps > 0:
            task.status = TaskStatus.COMPLETED.value

        return True

    def complete_task(self, task_id: str) -> bool:
        """标记任务为已完成。

        Args:
            task_id: 任务 ID。

        Returns:
            bool: 是否成功。
        """
        task = self._tasks.get(task_id)
        if task is None:
            return False
        task.status = TaskStatus.COMPLETED.value
        task.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 移入历史
        self._history.append(task)
        return True

    def fail_task(self, task_id: str, reason: str = "") -> bool:
        """标记任务为失败。

        Args:
            task_id: 任务 ID。
            reason: 失败原因。

        Returns:
            bool: 是否成功。
        """
        task = self._tasks.get(task_id)
        if task is None:
            return False
        task.status = TaskStatus.FAILED.value
        task.metadata["failure_reason"] = reason
        task.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return True

    def cancel_task(self, task_id: str) -> bool:
        """取消任务。

        Args:
            task_id: 任务 ID。

        Returns:
            bool: 是否成功。
        """
        task = self._tasks.get(task_id)
        if task is None:
            return False
        task.status = TaskStatus.CANCELLED.value
        task.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return True

    # ── 查询 API ──────────────────────────────────────────────────

    def get_task(self, task_id: str) -> Optional[Task]:
        """根据 ID 获取任务。

        Args:
            task_id: 任务 ID。

        Returns:
            Task 或 None。
        """
        return self._tasks.get(task_id)

    def get_progress(self, task_id: str) -> str:
        """获取任务进度。

        Args:
            task_id: 任务 ID。

        Returns:
            str: 进度描述（如 "3/5 (60%)"）。
        """
        task = self._tasks.get(task_id)
        if task is None:
            return "任务不存在"
        return f"{task.completed_steps}/{task.total_steps} ({task.progress_percent})"

    def get_status(self, task_id: str) -> str:
        """获取任务状态。

        Args:
            task_id: 任务 ID。

        Returns:
            str: 状态描述。
        """
        task = self._tasks.get(task_id)
        if task is None:
            return "任务不存在"
        return task.status

    def get_step_feedback(self, task_id: str) -> dict[str, Any]:
        """获取所有步骤的执行反馈（供 Planner.revise_plan 使用）。

        Args:
            task_id: 任务 ID。

        Returns:
            dict: 包含 step_results 的反馈字典。
        """
        task = self._tasks.get(task_id)
        if task is None:
            return {"step_results": {}}

        step_results = {}
        for step_num, sr in task.step_results.items():
            step_results[str(step_num)] = {
                "status": sr.status,
                "result": sr.result,
                "error": sr.error,
            }
        return {"step_results": step_results}

    def list_tasks(self, status: Optional[str] = None) -> list[Task]:
        """列出所有任务，可按状态筛选。

        Args:
            status: 可选的状态筛选条件。

        Returns:
            list[Task]: 任务列表。
        """
        if status is None:
            return list(self._tasks.values())
        return [t for t in self._tasks.values() if t.status == status]

    def get_stats(self) -> dict[str, int]:
        """获取任务统计信息。

        Returns:
            dict: 各状态的任务数量。
        """
        stats = {
            "total": len(self._tasks),
            "pending": 0,
            "running": 0,
            "completed": 0,
            "failed": 0,
            "cancelled": 0,
            "history": len(self._history),
        }
        for task in self._tasks.values():
            if task.status in stats:
                stats[task.status] += 1
        return stats

    def get_all_task_ids(self) -> list[str]:
        """获取所有任务 ID 列表。"""
        return list(self._tasks.keys())
