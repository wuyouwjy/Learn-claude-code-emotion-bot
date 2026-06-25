"""
s09_planner_agent — Planner 和 TaskManager 单元测试

测试 Planner 的计划生成、修订、验证，以及 TaskManager 的任务管理。
"""

import sys
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from planner import (
    Planner,
    Plan,
    PlanStep,
    StepStatus,
    ActionType,
    TASK_TEMPLATES,
)
from task_manager import TaskManager, Task, TaskStatus


# ═══════════════════════════════════════════════════════════════════
# PlanStep 数据模型
# ═══════════════════════════════════════════════════════════════════

class TestPlanStep:
    """测试 PlanStep 数据模型。"""

    def test_create_step(self):
        """测试创建步骤。"""
        step = PlanStep(step=1, action="search", description="搜索资料")
        assert step.step == 1
        assert step.action == "search"
        assert step.description == "搜索资料"
        assert step.status == "pending"
        assert step.result is None
        assert step.dependencies == []

    def test_step_to_dict(self):
        """测试步骤序列化。"""
        step = PlanStep(
            step=2,
            action="analyze",
            description="分析数据",
            status="completed",
            result="分析完成",
            dependencies=[1],
        )
        d = step.to_dict()
        assert d["step"] == 2
        assert d["action"] == "analyze"
        assert d["status"] == "completed"
        assert d["result"] == "分析完成"
        assert d["dependencies"] == [1]

    def test_step_from_dict(self):
        """测试步骤反序列化。"""
        data = {
            "step": 3,
            "action": "summarize",
            "description": "生成总结",
            "status": "pending",
            "result": None,
            "dependencies": [1, 2],
            "metadata": {},
        }
        step = PlanStep.from_dict(data)
        assert step.step == 3
        assert step.action == "summarize"
        assert step.dependencies == [1, 2]

    def test_step_status_enum(self):
        """测试步骤状态枚举。"""
        assert StepStatus.PENDING.value == "pending"
        assert StepStatus.COMPLETED.value == "completed"
        assert StepStatus.FAILED.value == "failed"

    def test_action_type_enum(self):
        """测试动作类型枚举。"""
        assert ActionType.SEARCH.value == "search"
        assert ActionType.ANALYZE.value == "analyze"
        assert ActionType.SUMMARIZE.value == "summarize"


# ═══════════════════════════════════════════════════════════════════
# Plan 数据模型
# ═══════════════════════════════════════════════════════════════════

class TestPlan:
    """测试 Plan 数据模型。"""

    def test_create_plan(self):
        """测试创建计划。"""
        steps = [
            PlanStep(step=1, action="search", description="搜索"),
            PlanStep(step=2, action="summarize", description="总结"),
        ]
        plan = Plan(task="测试任务", steps=steps, version=1)
        assert plan.task == "测试任务"
        assert len(plan.steps) == 2
        assert plan.version == 1

    def test_plan_to_json(self):
        """测试计划 JSON 序列化。"""
        steps = [PlanStep(step=1, action="search", description="搜索")]
        plan = Plan(task="测试", steps=steps)
        json_str = plan.to_json()
        assert "测试" in json_str
        assert "搜索" in json_str
        assert '"step": 1' in json_str

    def test_plan_from_json(self):
        """测试计划 JSON 反序列化。"""
        json_str = (
            '{"task": "测试", "steps": ['
            '{"step": 1, "action": "search", "description": "搜索", '
            '"status": "pending", "result": null, "dependencies": [], "metadata": {}}'
            '], "created_at": "", "version": 1}'
        )
        plan = Plan.from_json(json_str)
        assert plan.task == "测试"
        assert len(plan.steps) == 1
        assert plan.steps[0].action == "search"


# ═══════════════════════════════════════════════════════════════════
# Planner 核心功能
# ═══════════════════════════════════════════════════════════════════

class TestPlanner:
    """测试 Planner 规划器。"""

    @pytest.fixture
    def planner(self):
        return Planner()

    def test_create_plan_learning(self, planner):
        """测试：生成学习类计划。"""
        plan = planner.create_plan("帮我制定一个学习机器学习的计划")
        assert plan is not None
        assert len(plan.steps) > 0
        assert plan.task == "帮我制定一个学习机器学习的计划"
        assert plan.version == 1
        # 验证步骤结构
        for step in plan.steps:
            assert step.action in [a.value for a in ActionType]
            assert step.description

    def test_create_plan_summarize(self, planner):
        """测试：生成总结类计划。"""
        plan = planner.create_plan("帮我总结情感AI的发展现状")
        assert len(plan.steps) > 0
        # 应匹配"总结"模板（含 search → analyze → summarize）
        actions = [s.action for s in plan.steps]
        assert "search" in actions or "analyze" in actions
        assert "summarize" in actions

    def test_create_plan_compare(self, planner):
        """测试：生成对比类计划。"""
        plan = planner.create_plan("比较Python和Java的优缺点")
        assert len(plan.steps) > 0
        actions = [s.action for s in plan.steps]
        assert "compare" in actions

    def test_create_plan_default(self, planner):
        """测试：无匹配模板时使用默认模板。"""
        plan = planner.create_plan("帮我做一件事")
        assert len(plan.steps) > 0
        # 应该使用默认模板
        assert len(plan.steps) >= 2

    def test_create_plan_topic_extraction(self, planner):
        """测试：主题词提取。"""
        plan = planner.create_plan("学习Python编程")
        # 步骤描述中应包含"Python"相关内容
        found = False
        for step in plan.steps:
            if "Python" in step.description or "python" in step.description.lower():
                found = True
                break
        assert found

    def test_create_plan_all_steps_pending(self, planner):
        """测试：新生成的计划所有步骤应为 pending。"""
        plan = planner.create_plan("学习深度学习")
        for step in plan.steps:
            assert step.status == "pending"

    def test_create_plan_progressive_step_numbers(self, planner):
        """测试：步骤编号应该递增。"""
        plan = planner.create_plan("制定一个健身计划")
        for i, step in enumerate(plan.steps, start=1):
            assert step.step == i


# ═══════════════════════════════════════════════════════════════════
# Plan Revision（计划修订）
# ═══════════════════════════════════════════════════════════════════

class TestPlanRevision:
    """测试计划修订功能。"""

    @pytest.fixture
    def planner(self):
        return Planner()

    @pytest.fixture
    def sample_plan(self, planner):
        return planner.create_plan("学习机器学习")

    def test_revise_plan_increments_version(self, planner, sample_plan):
        """测试：修订增加版本号。"""
        feedback = {"step_results": {}}
        revised = planner.revise_plan(sample_plan, feedback)
        assert revised.version == sample_plan.version + 1

    def test_revise_plan_handles_failed_step(self, planner, sample_plan):
        """测试：步骤失败时插入补救步骤。"""
        feedback = {
            "step_results": {
                "1": {
                    "status": "failed",
                    "result": None,
                    "error": "搜索超时",
                }
            }
        }
        revised = planner.revise_plan(sample_plan, feedback)
        assert len(revised.steps) > len(sample_plan.steps)
        # 应有重试/补救步骤
        has_retry = any(
            s.metadata.get("is_revision") for s in revised.steps
        )
        assert has_retry

    def test_revise_plan_preserves_task(self, planner, sample_plan):
        """测试：修订后任务描述不变。"""
        feedback = {"step_results": {"1": {"status": "failed", "error": "err"}}}
        revised = planner.revise_plan(sample_plan, feedback)
        assert revised.task == sample_plan.task

    def test_revise_plan_renumbers_steps(self, planner, sample_plan):
        """测试：修订后步骤重新编号。"""
        feedback = {"step_results": {"1": {"status": "failed", "error": "err"}}}
        revised = planner.revise_plan(sample_plan, feedback)
        for i, step in enumerate(revised.steps, start=1):
            assert step.step == i


# ═══════════════════════════════════════════════════════════════════
# Plan Validation（计划验证）
# ═══════════════════════════════════════════════════════════════════

class TestPlanValidation:
    """测试计划验证功能。"""

    @pytest.fixture
    def planner(self):
        return Planner()

    def test_validate_valid_plan(self, planner):
        """测试：验证有效计划。"""
        plan = planner.create_plan("学习Python")
        is_valid, msg = Planner.validate_plan(plan)
        assert is_valid
        assert "通过" in msg

    def test_validate_empty_plan(self):
        """测试：验证空计划。"""
        plan = Plan(task="测试", steps=[])
        is_valid, msg = Planner.validate_plan(plan)
        assert not is_valid

    def test_validate_missing_description(self):
        """测试：验证缺少描述的步骤。"""
        step = PlanStep(step=1, action="search", description="")
        plan = Plan(task="测试", steps=[step])
        is_valid, msg = Planner.validate_plan(plan)
        assert not is_valid

    def test_validate_circular_dependency(self):
        """测试：验证循环依赖。"""
        step1 = PlanStep(step=1, action="search", description="步骤1")
        step2 = PlanStep(step=2, action="summarize", description="步骤2", dependencies=[2])  # 依赖自己
        plan = Plan(task="测试", steps=[step1, step2])
        is_valid, msg = Planner.validate_plan(plan)
        assert not is_valid


# ═══════════════════════════════════════════════════════════════════
# Plan Save/Load
# ═══════════════════════════════════════════════════════════════════

class TestPlanPersistence:
    """测试计划的保存和加载。"""

    @pytest.fixture
    def planner(self):
        return Planner()

    def test_save_and_load_plan(self, planner, tmp_path):
        """测试：保存并加载计划。"""
        plan = planner.create_plan("学习Python")
        filepath = tmp_path / "test_plan.json"

        Planner.save_plan(plan, str(filepath))
        assert filepath.exists()

        loaded = Planner.load_plan(str(filepath))
        assert loaded.task == plan.task
        assert len(loaded.steps) == len(plan.steps)
        assert loaded.version == plan.version

    def test_load_nonexistent_file(self):
        """测试：加载不存在的文件抛出异常。"""
        with pytest.raises(FileNotFoundError):
            Planner.load_plan("/nonexistent/path/plan.json")


# ═══════════════════════════════════════════════════════════════════
# TaskManager
# ═══════════════════════════════════════════════════════════════════

class TestTaskManager:
    """测试 TaskManager 任务管理器。"""

    @pytest.fixture
    def tm(self):
        return TaskManager()

    def test_create_task(self, tm):
        """测试：创建任务。"""
        task = tm.create_task("测试任务", total_steps=3)
        assert task.task_id.startswith("task_")
        assert task.description == "测试任务"
        assert task.total_steps == 3
        assert task.status == TaskStatus.PENDING.value

    def test_start_task(self, tm):
        """测试：启动任务。"""
        task = tm.create_task("测试", total_steps=2)
        ok = tm.start_task(task.task_id)
        assert ok
        assert tm.get_task(task.task_id).status == TaskStatus.RUNNING.value

    def test_update_step(self, tm):
        """测试：更新步骤状态。"""
        task = tm.create_task("测试", total_steps=2)
        tm.start_task(task.task_id)
        ok = tm.update_step(task.task_id, 1, "completed", result="步骤1完成")
        assert ok

        t = tm.get_task(task.task_id)
        assert t.step_results[1].status == "completed"
        assert t.step_results[1].result == "步骤1完成"

    def test_get_progress(self, tm):
        """测试：获取进度。"""
        task = tm.create_task("测试", total_steps=3)
        tm.start_task(task.task_id)
        tm.update_step(task.task_id, 1, "completed")
        tm.update_step(task.task_id, 2, "completed")
        progress = tm.get_progress(task.task_id)
        assert "2/3" in progress or "67%" in progress

    def test_complete_task(self, tm):
        """测试：完成任务。"""
        task = tm.create_task("测试", total_steps=1)
        tm.start_task(task.task_id)
        tm.update_step(task.task_id, 1, "completed")
        tm.complete_task(task.task_id)
        assert tm.get_task(task.task_id).status == TaskStatus.COMPLETED.value

    def test_fail_task(self, tm):
        """测试：任务失败。"""
        task = tm.create_task("测试", total_steps=2)
        tm.fail_task(task.task_id, reason="执行错误")
        assert tm.get_task(task.task_id).status == TaskStatus.FAILED.value

    def test_cancel_task(self, tm):
        """测试：取消任务。"""
        task = tm.create_task("测试", total_steps=2)
        tm.cancel_task(task.task_id)
        assert tm.get_task(task.task_id).status == TaskStatus.CANCELLED.value

    def test_get_stats(self, tm):
        """测试：获取统计。"""
        tm.create_task("任务1")
        tm.create_task("任务2")
        stats = tm.get_stats()
        assert stats["total"] == 2
        assert stats["pending"] == 2

    def test_list_tasks(self, tm):
        """测试：列出任务。"""
        tm.create_task("任务A")
        tm.create_task("任务B")
        tasks = tm.list_tasks()
        assert len(tasks) == 2

    def test_get_nonexistent_task(self, tm):
        """测试：查询不存在的任务。"""
        assert tm.get_task("nonexistent") is None

    def test_update_step_tracks_retries(self, tm):
        """测试：跟踪步骤重试。"""
        task = tm.create_task("测试", total_steps=1)
        tm.update_step(task.task_id, 1, "failed", error="err1")
        tm.update_step(task.task_id, 1, "running")  # 重试
        sr = tm.get_task(task.task_id).step_results[1]
        assert sr.retries == 1

    def test_get_step_feedback(self, tm):
        """测试：获取步骤反馈。"""
        task = tm.create_task("测试", total_steps=2)
        tm.update_step(task.task_id, 1, "completed", result="ok")
        tm.update_step(task.task_id, 2, "failed", error="oops")
        fb = tm.get_step_feedback(task.task_id)
        assert "1" in fb["step_results"]
        assert "2" in fb["step_results"]
        assert fb["step_results"]["2"]["error"] == "oops"

    def test_task_progress_property(self, tm):
        """测试：任务进度属性。"""
        task = tm.create_task("测试", total_steps=4)
        tm.update_step(task.task_id, 1, "completed")
        tm.update_step(task.task_id, 2, "completed")
        assert task.progress == 0.5
        assert task.progress_percent == "50%"

    def test_multiple_tasks_independent(self, tm):
        """测试：多任务独立管理。"""
        t1 = tm.create_task("任务1", total_steps=2)
        t2 = tm.create_task("任务2", total_steps=3)
        tm.update_step(t1.task_id, 1, "completed")
        tm.update_step(t2.task_id, 1, "completed")
        assert tm.get_task(t1.task_id).completed_steps == 1
        assert tm.get_task(t2.task_id).completed_steps == 1
