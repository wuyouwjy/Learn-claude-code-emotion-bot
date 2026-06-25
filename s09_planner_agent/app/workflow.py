"""
s09_planner_agent — WorkflowEngine 模块（工作流引擎）

核心职责：
  - 按顺序执行计划中的步骤
  - 协调调用 Tool / Memory / LLM 等模块
  - 处理步骤间的依赖关系
  - 错误捕获和重试
  - 触发计划修订

执行流程：
    Plan → 检查依赖 → 执行步骤 → 记录结果 → 判断是否需要修订
                                              ├─ 全部完成 → 返回结果
                                              └─ 有失败 → 触发 Planner.revise_plan()
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Callable, Optional

from planner import Plan, PlanStep, StepStatus, ActionType
from task_manager import Task, TaskManager


# ═══════════════════════════════════════════════════════════════════════
# 模拟工具函数（Mock Tools）
# ═══════════════════════════════════════════════════════════════════════

def mock_search(query: str) -> str:
    """模拟搜索工具。"""
    return (
        f"[搜索] 已检索关键词「{query}」，"
        f"找到相关资料（模拟数据）"
    )


def mock_analyze(content: str) -> str:
    """模拟分析工具。"""
    return (
        f"[分析] 对「{content}」进行了结构化分析，"
        f"提取了关键要点和内在逻辑关系"
    )


def mock_calculate(expression: str) -> str:
    """模拟计算工具。"""
    return f"[计算] 对「{expression}」执行了计算，得到模拟结果"


def mock_summarize(content: str) -> str:
    """模拟总结工具。"""
    return (
        f"[总结] 将「{content}」归纳为要点：\n"
        f"  1. 核心概念清晰\n"
        f"  2. 逻辑结构完整\n"
        f"  3. 实用性强"
    )


def mock_compare(items: str) -> str:
    """模拟对比工具。"""
    return (
        f"[对比] 对「{items}」进行了多维度对比分析：\n"
        f"  - 维度一：各有优劣\n"
        f"  - 维度二：需要根据具体场景选择"
    )


def mock_plan(topic: str) -> str:
    """模拟制定计划工具。"""
    return (
        f"[计划] 为「{topic}」制定了执行方案：\n"
        f"  阶段一：准备与调研\n"
        f"  阶段二：核心实施\n"
        f"  阶段三：验证与优化"
    )


# 动作类型 → 模拟工具函数映射
ACTION_TO_TOOL: dict[str, Callable[..., str]] = {
    ActionType.SEARCH.value: mock_search,
    ActionType.ANALYZE.value: mock_analyze,
    ActionType.CALCULATE.value: mock_calculate,
    ActionType.SUMMARIZE.value: mock_summarize,
    ActionType.COMPARE.value: mock_compare,
    ActionType.PLAN.value: mock_plan,
    # 以下动作由引擎内部处理
    ActionType.MEMORY.value: lambda x: f"[记忆] {x}",
    ActionType.EXECUTE.value: lambda x: f"[执行] {x}",
    ActionType.EVALUATE.value: lambda x: f"[评估] {x}",
    ActionType.ASK.value: lambda x: f"[询问用户] {x}",
}


class WorkflowEngine:
    """工作流引擎。

    负责按序执行计划中的步骤，协调各模块（工具/记忆/LLM），
    处理错误并决定是否触发计划修订。

    使用方式：
        engine = WorkflowEngine(task_manager=task_manager)
        result = engine.execute_plan(plan, task)
        # result 包含各步骤的执行结果

    Attributes:
        task_manager: 关联的任务管理器。
        tools: 可用的工具映射（action_name → callable）。
        max_retries: 每个步骤的最大重试次数。
        auto_revise: 是否在步骤失败时自动触发计划修订。
    """

    def __init__(
        self,
        task_manager: TaskManager,
        tools: Optional[dict[str, Callable[..., str]]] = None,
        memory: Any = None,
        llm_client: Any = None,
        max_retries: int = 2,
        auto_revise: bool = False,
    ) -> None:
        """初始化工作流引擎。

        Args:
            task_manager: 任务管理器实例。
            tools: 自定义工具映射。None 则使用默认的 ACTION_TO_TOOL。
            memory: 记忆模块实例（可选）。
            llm_client: LLM 客户端实例（可选）。
            max_retries: 步骤失败后的最大重试次数。
            auto_revise: 是否自动触发计划修订。
        """
        self.task_manager = task_manager
        self.tools: dict[str, Callable[..., str]] = tools or ACTION_TO_TOOL
        self.memory = memory
        self.llm_client = llm_client
        self.max_retries = max_retries
        self.auto_revise = auto_revise

        # 执行日志
        self.execution_log: list[str] = []

        # 步骤回调（step_number → callable，用于外部监听）
        self._step_callbacks: dict[int, list[Callable[[PlanStep, str], None]]] = {}

    # ── 核心 API ──────────────────────────────────────────────────

    def execute_plan(
        self,
        plan: Plan,
        task: Task,
        on_plan_revision: Optional[Callable[[Plan, dict[str, Any]], Plan]] = None,
    ) -> dict[str, Any]:
        """执行一个完整的计划。

        执行流程：
          1. 逐个步骤执行（检查依赖关系）
          2. 每个步骤调用对应工具
          3. 记录结果到 TaskManager
          4. 如果步骤失败，根据配置决定是否重试或修订

        Args:
            plan: 要执行的计划。
            task: 关联的任务实例。
            on_plan_revision: 计划修订回调函数，接收 (plan, feedback) 返回新 plan。
                              为 None 时使用默认的失败即跳过策略。

        Returns:
            dict: {
                "task_id": str,
                "completed": bool,
                "total_steps": int,
                "completed_steps": int,
                "failed_steps": int,
                "results": dict[int, str],
                "log": list[str],
            }
        """
        self.execution_log = []
        results: dict[int, str] = {}
        failed_steps: int = 0

        self._log(f"开始执行计划：「{plan.task}」（{len(plan.steps)} 个步骤）")
        self.task_manager.start_task(task.task_id)

        # 对步骤按编号排序
        sorted_steps = sorted(plan.steps, key=lambda s: s.step)

        for step in sorted_steps:
            # 检查依赖
            if not self._dependencies_met(step, results):
                self._log(f"  步骤 {step.step} 依赖未满足，跳过")
                self.task_manager.update_step(
                    task.task_id, step.step, StepStatus.SKIPPED.value,
                    result="前置步骤未完成",
                )
                continue

            # 执行步骤（含重试）
            step_result = self._execute_step_with_retry(step, task.task_id)

            results[step.step] = step_result

            if step_result.startswith("[失败]"):
                failed_steps += 1
                # 触发修订回调
                if self.auto_revise and on_plan_revision:
                    feedback = self.task_manager.get_step_feedback(task.task_id)
                    new_plan = on_plan_revision(plan, feedback)
                    self._log(f"  ↳ 触发计划修订 → v{new_plan.version}")
                    # 用新计划继续执行剩余步骤（递归，但需要确保不重复执行已完成步骤）
                    remaining = self._execute_remaining(new_plan, task, results)
                    results.update(remaining)
                    break  # 修订后退出当前循环
            else:
                self._log(f"  ✓ 步骤 {step.step} 完成")

        # 更新任务状态
        if failed_steps == 0:
            self.task_manager.complete_task(task.task_id)
        elif failed_steps < len(plan.steps):
            self.task_manager.complete_task(task.task_id)
        else:
            self.task_manager.fail_task(task.task_id, "所有步骤均失败")

        self._log(f"执行结束：{task.completed_steps}/{task.total_steps} 完成")

        return {
            "task_id": task.task_id,
            "completed": failed_steps == 0,
            "total_steps": len(plan.steps),
            "completed_steps": task.completed_steps,
            "failed_steps": failed_steps,
            "results": results,
            "log": list(self.execution_log),
        }

    def execute_step(self, step: PlanStep, task_id: str) -> str:
        """执行单个步骤（不含重试）。

        Args:
            step: 要执行的步骤。
            task_id: 关联的任务 ID。

        Returns:
            str: 执行结果文本。
        """
        # 更新步骤状态为运行中
        self.task_manager.update_step(task_id, step.step, StepStatus.RUNNING.value)
        self._log(f"  ▶ 步骤 {step.step}：{step.description}")

        # 获取对应工具
        tool = self.tools.get(step.action)
        if tool is None:
            error_msg = f"未知的动作类型：{step.action}"
            self.task_manager.update_step(
                task_id, step.step, StepStatus.FAILED.value,
                error=error_msg,
            )
            return f"[失败] {error_msg}"

        # 执行工具调用
        try:
            # 对记忆操作特殊处理
            if step.action == ActionType.MEMORY.value and self.memory:
                result = self.memory.retrieve_relevant_memory(step.description)
            else:
                result = tool(step.description)

            # 记录成功
            self.task_manager.update_step(
                task_id, step.step, StepStatus.COMPLETED.value,
                result=result,
            )
            return result

        except Exception as e:
            error_msg = f"{type(e).__name__}: {e}"
            self.task_manager.update_step(
                task_id, step.step, StepStatus.FAILED.value,
                error=error_msg,
            )
            return f"[失败] {error_msg}"

    # ── 私有方法 ──────────────────────────────────────────────────

    def _execute_step_with_retry(self, step: PlanStep, task_id: str) -> str:
        """执行步骤，失败时自动重试。

        Args:
            step: 要执行的步骤。
            task_id: 关联的任务 ID。

        Returns:
            str: 执行结果。
        """
        for attempt in range(self.max_retries + 1):
            result = self.execute_step(step, task_id)

            if not result.startswith("[失败]"):
                return result

            if attempt < self.max_retries:
                self._log(f"    ↳ 重试 {attempt + 1}/{self.max_retries}...")

        return result

    def _dependencies_met(self, step: PlanStep, results: dict[int, str]) -> bool:
        """检查步骤的所有依赖是否已满足。

        Args:
            step: 当前步骤。
            results: 已完成步骤的结果映射。

        Returns:
            bool: 依赖是否满足。
        """
        if not step.dependencies:
            return True

        for dep in step.dependencies:
            if dep not in results:
                return False
            # 依赖步骤的结果以 [失败] 开头也算不满足
            if results[dep].startswith("[失败]"):
                return False

        return True

    def _execute_remaining(
        self, plan: Plan, task: Task, completed: dict[int, str]
    ) -> dict[int, str]:
        """执行计划中尚未完成的步骤。

        Args:
            plan: 修订后的计划。
            task: 关联的任务。
            completed: 已完成的步骤结果。

        Returns:
            dict: 新增的步骤结果。
        """
        new_results: dict[int, str] = {}
        for step in plan.steps:
            if step.step in completed:
                continue
            if not self._dependencies_met(step, {**completed, **new_results}):
                continue
            step_result = self._execute_step_with_retry(step, task.task_id)
            new_results[step.step] = step_result
        return new_results

    def _log(self, message: str) -> None:
        """添加执行日志。"""
        self.execution_log.append(
            f"[{datetime.now().strftime('%H:%M:%S')}] {message}"
        )

    # ── 回调管理 ──────────────────────────────────────────────────

    def on_step_complete(
        self, step_number: int, callback: Callable[[PlanStep, str], None]
    ) -> None:
        """注册步骤完成回调。

        Args:
            step_number: 步骤编号。
            callback: 回调函数，接收 (step, result)。
        """
        if step_number not in self._step_callbacks:
            self._step_callbacks[step_number] = []
        self._step_callbacks[step_number].append(callback)

    def _notify_step(self, step: PlanStep, result: str) -> None:
        """通知步骤完成回调。"""
        for cb in self._step_callbacks.get(step.step, []):
            try:
                cb(step, result)
            except Exception:
                pass
