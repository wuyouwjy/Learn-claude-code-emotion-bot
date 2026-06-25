"""
s09_planner_agent — PlanningAgent 模块（规划智能体）

核心职责：
  - 作为 Planner + TaskManager + WorkflowEngine 的协调中枢
  - 接收用户任务 → 规划 → 执行 → 反馈 → 修订 → 完成
  - 对外提供统一的 run() 接口

架构定位：
    Planner（决策者）   ← 负责"想"：拆解任务、生成计划、修订计划
    Agent（协调者）     ← 负责"管"：串联各模块、维护状态
    WorkflowEngine（执行者） ← 负责"做"：按序执行步骤、调用工具

设计原则：
  - Agent 不亲自执行步骤，只负责调度
  - 所有执行结果通过 TaskManager 记录
  - 计划修订通过 Planner.revise_plan() 完成
"""

from __future__ import annotations

from typing import Any, Optional

from planner import Planner, Plan, PlanStep
from task_manager import Task, TaskManager, TaskStatus
from workflow import WorkflowEngine


class PlanningAgent:
    """规划情感智能体。

    将系统从"被动响应式 Agent"升级为"自主规划式 Agent"。
    具备完整的 P(Plan) - E(Execute) - R(Revise) 循环能力。

    使用方式：
        agent = PlanningAgent()
        result = agent.run("帮我制定学习机器学习的计划")
        print(result["summary"])

    Attributes:
        planner: 任务规划器。
        task_manager: 任务管理器。
        workflow: 工作流引擎。
        memory: 记忆模块。
        max_revisions: 最大计划修订次数。
    """

    def __init__(
        self,
        planner: Optional[Planner] = None,
        task_manager: Optional[TaskManager] = None,
        workflow: Optional[WorkflowEngine] = None,
        memory: Any = None,
        llm_client: Any = None,
        emotion_detector: Any = None,
        persona_selector: Any = None,
        max_revisions: int = 3,
    ) -> None:
        """初始化规划智能体。

        Args:
            planner: Planner 实例，None 则创建默认实例。
            task_manager: TaskManager 实例，None 则创建默认实例。
            workflow: WorkflowEngine 实例，None 则创建默认实例。
            memory: 记忆模块。
            llm_client: LLM 客户端。
            emotion_detector: 情绪检测器。
            persona_selector: 人格选择器。
            max_revisions: 最大计划修订次数（防止无限循环）。
        """
        self.planner = planner or Planner()
        self.task_manager = task_manager or TaskManager()
        self.workflow = workflow or WorkflowEngine(
            task_manager=self.task_manager,
            memory=memory,
            llm_client=llm_client,
        )
        self.memory = memory
        self.llm_client = llm_client
        self.emotion_detector = emotion_detector
        self.persona_selector = persona_selector
        self.max_revisions = max_revisions

        # 当前正在执行的计划
        self.current_plan: Optional[Plan] = None
        self.current_task: Optional[Task] = None

        # 执行历史
        self.execution_history: list[dict[str, Any]] = []

    # ── 核心 API ──────────────────────────────────────────────────

    def run(
        self,
        user_input: str,
        context: Optional[dict[str, Any]] = None,
        auto_execute: bool = True,
    ) -> dict[str, Any]:
        """运行完整的 Plan-Execute-Revise 循环。

        流程：
          1. 检测情绪（如果有 emotion_detector）
          2. 创建计划（Planner.create_plan）
          3. 创建任务（TaskManager.create_task）
          4. 执行计划（WorkflowEngine.execute_plan）
          5. 如有步骤失败 → 修订计划 → 重新执行
          6. 返回汇总结果

        Args:
            user_input: 用户输入的任务描述。
            context: 可选的上下文信息。
            auto_execute: 是否自动执行计划（False 则只生成计划不执行）。

        Returns:
            dict: {
                "task_id": str,
                "plan": dict,                 # 计划的序列化字典
                "completed": bool,
                "plan_version": int,
                "revision_count": int,
                "results": dict[int, str],    # 步骤编号 → 结果
                "summary": str,               # 人类可读的摘要
                "log": list[str],             # 执行日志
            }
        """
        # 构建上下文
        ctx = context or {}
        if self.emotion_detector:
            emotion = self.emotion_detector.detect(user_input)
            ctx["emotion"] = emotion

        # 选择人格
        persona_name = ""
        if self.persona_selector:
            emotion = ctx.get("emotion", "neutral")
            persona = self.persona_selector.select(emotion, user_input)
            persona_name = persona.name
            ctx["persona_name"] = persona_name

        # 1. 创建计划
        plan = self.planner.create_plan(user_input, context=ctx)

        # 验证计划
        is_valid, err_msg = Planner.validate_plan(plan)
        if not is_valid:
            return {
                "task_id": "",
                "plan": plan.to_dict(),
                "completed": False,
                "plan_version": plan.version,
                "revision_count": 0,
                "results": {},
                "summary": f"计划验证失败：{err_msg}",
                "log": [],
                "error": err_msg,
            }

        self.current_plan = plan

        # 2. 创建任务
        task = self.task_manager.create_task(
            description=user_input,
            total_steps=len(plan.steps),
            metadata={"plan_version": plan.version, "emotion": ctx.get("emotion", "")},
        )
        self.current_task = task

        # 3. 执行计划（含修订循环）
        revision_count = 0
        current_plan = plan
        final_result: dict[str, Any] = {}

        while revision_count <= self.max_revisions:
            if auto_execute:
                result = self.workflow.execute_plan(
                    current_plan, task,
                    on_plan_revision=self._on_plan_revision,
                )

                if result["completed"]:
                    final_result = result
                    break

                # 有步骤失败 → 修订计划
                if revision_count < self.max_revisions:
                    feedback = self.task_manager.get_step_feedback(task.task_id)
                    old_version = current_plan.version
                    current_plan = self.planner.revise_plan(current_plan, feedback)
                    revision_count += 1

                    # 更新任务的步骤数
                    task.total_steps = len(current_plan.steps)
                    task.metadata["plan_version"] = current_plan.version
                    self.current_plan = current_plan
                else:
                    final_result = result
                    break
            else:
                # 不执行，只返回计划
                final_result = {
                    "task_id": task.task_id,
                    "completed": True,
                    "total_steps": len(plan.steps),
                    "completed_steps": 0,
                    "failed_steps": 0,
                    "results": {},
                    "log": ["计划已生成（未执行）"],
                }
                break

        # 4. 构建返回结果
        return self._build_result(
            plan=plan,
            task=task,
            exec_result=final_result,
            revision_count=revision_count,
            persona_name=persona_name,
        )

    def plan_only(self, user_input: str) -> dict[str, Any]:
        """仅生成计划，不执行。

        用于预览或人工审核计划。

        Args:
            user_input: 用户任务描述。

        Returns:
            dict: 包含计划信息的字典。
        """
        return self.run(user_input, auto_execute=False)

    def execute_task(self, task_id: str) -> dict[str, Any]:
        """单独执行某个已创建的任务。

        Args:
            task_id: 任务 ID。

        Returns:
            dict: 执行结果。
        """
        task = self.task_manager.get_task(task_id)
        if task is None:
            return {"error": f"任务 {task_id} 不存在"}

        if self.current_plan is None:
            return {"error": "没有关联的计划"}

        return self.workflow.execute_plan(self.current_plan, task)

    # ── 查询 API ──────────────────────────────────────────────────

    def get_current_plan(self) -> Optional[Plan]:
        """获取当前正在执行的计划。"""
        return self.current_plan

    def get_current_task(self) -> Optional[Task]:
        """获取当前正在执行的任务。"""
        return self.current_task

    def get_task_progress(self) -> str:
        """获取当前任务的进度。"""
        if self.current_task is None:
            return "无活跃任务"
        return self.task_manager.get_progress(self.current_task.task_id)

    def get_stats(self) -> dict[str, Any]:
        """获取智能体的统计信息。

        Returns:
            dict: 任务统计 + 记忆统计。
        """
        stats = self.task_manager.get_stats()
        stats["execution_count"] = len(self.execution_history)
        stats["current_plan_version"] = (
            self.current_plan.version if self.current_plan else 0
        )
        return stats

    def list_history(self) -> list[dict[str, Any]]:
        """获取执行历史。"""
        return list(self.execution_history)

    # ── 私有方法 ──────────────────────────────────────────────────

    def _on_plan_revision(self, plan: Plan, feedback: dict[str, Any]) -> Plan:
        """计划修订回调（传递给 WorkflowEngine）。"""
        return self.planner.revise_plan(plan, feedback)

    def _build_result(
        self,
        plan: Plan,
        task: Task,
        exec_result: dict[str, Any],
        revision_count: int,
        persona_name: str = "",
    ) -> dict[str, Any]:
        """构建最终返回结果。

        Args:
            plan: 最终计划。
            task: 任务对象。
            exec_result: 执行结果。
            revision_count: 修订次数。
            persona_name: 当前人格名称。

        Returns:
            dict: 完整的返回结果。
        """
        # ── 将 TaskManager 中步骤的实际状态同步回 plan ──
        plan_dict = plan.to_dict()
        for step_dict in plan_dict["steps"]:
            step_num = step_dict["step"]
            sr = task.step_results.get(step_num)
            if sr is not None:
                step_dict["status"] = sr.status
                step_dict["result"] = sr.result

        # 构建人类可读的摘要
        summary_lines = [
            f"📋 任务：{plan.task}",
            f"📊 状态：{'✅ 完成' if exec_result.get('completed') else '⚠ 未完全完成'}",
            f"📝 计划版本：v{plan.version}（修订 {revision_count} 次）",
            f"📈 步骤：{exec_result.get('completed_steps', 0)}/{exec_result.get('total_steps', 0)} 完成",
            f"",
            "📌 执行步骤：",
        ]

        for step_dict in plan_dict["steps"]:
            status_icon = {
                "completed": "✅",
                "failed": "❌",
                "skipped": "⏭️",
                "pending": "⏳",
                "running": "▶️",
            }.get(step_dict["status"], "❓")

            step_result = exec_result.get("results", {}).get(step_dict["step"], "") or step_dict.get("result", "")
            result_preview = (
                step_result[:80] + "..." if step_result and len(step_result) > 80
                else step_result
            )

            summary_lines.append(
                f"  {status_icon} 步骤{step_dict['step']}：{step_dict['description']}"
            )
            if step_result:
                summary_lines.append(f"      ↳ {result_preview}")

        # 记录执行历史
        history_entry = {
            "task_id": task.task_id,
            "task_description": plan.task,
            "completed": exec_result.get("completed", False),
            "plan_version": plan.version,
            "revision_count": revision_count,
            "total_steps": len(plan.steps),
            "completed_steps": exec_result.get("completed_steps", 0),
        }
        self.execution_history.append(history_entry)

        return {
            "task_id": task.task_id,
            "plan": plan_dict,
            "completed": exec_result.get("completed", False),
            "plan_version": plan.version,
            "revision_count": revision_count,
            "results": exec_result.get("results", {}),
            "summary": "\n".join(summary_lines),
            "log": exec_result.get("log", []),
            "persona_name": persona_name,
            "stats": self.get_stats(),
        }
