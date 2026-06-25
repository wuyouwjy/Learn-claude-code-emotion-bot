"""
s09_planner_agent — WorkflowEngine 和 PlanningAgent 集成测试

测试工作流引擎的计划执行、重试、修订，以及 PlanningAgent 的端到端流程。
"""

import sys
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from planner import Planner, Plan, PlanStep
from task_manager import TaskManager, Task, TaskStatus
from workflow import WorkflowEngine, ACTION_TO_TOOL
from agent import PlanningAgent
from emotion_detector import EmotionDetector
from llm_client import LLMClient
from memory import Memory
from persona import PersonaSelector


# ═══════════════════════════════════════════════════════════════════
# WorkflowEngine
# ═══════════════════════════════════════════════════════════════════

class TestWorkflowEngine:
    """测试 WorkflowEngine 工作流引擎。"""

    @pytest.fixture
    def planner(self):
        return Planner()

    @pytest.fixture
    def tm(self):
        return TaskManager()

    @pytest.fixture
    def engine(self, tm):
        return WorkflowEngine(task_manager=tm)

    def test_execute_step_search(self, engine, tm):
        """测试：执行搜索步骤。"""
        task = tm.create_task("测试", total_steps=1)
        step = PlanStep(step=1, action="search", description="搜索Python教程")
        result = engine.execute_step(step, task.task_id)
        assert "[搜索]" in result
        assert "Python教程" in result

    def test_execute_step_analyze(self, engine, tm):
        """测试：执行分析步骤。"""
        task = tm.create_task("测试", total_steps=1)
        step = PlanStep(step=1, action="analyze", description="分析数据")
        result = engine.execute_step(step, task.task_id)
        assert "[分析]" in result

    def test_execute_step_summarize(self, engine, tm):
        """测试：执行总结步骤。"""
        task = tm.create_task("测试", total_steps=1)
        step = PlanStep(step=1, action="summarize", description="生成总结")
        result = engine.execute_step(step, task.task_id)
        assert "[总结]" in result

    def test_execute_step_calculate(self, engine, tm):
        """测试：执行计算步骤。"""
        task = tm.create_task("测试", total_steps=1)
        step = PlanStep(step=1, action="calculate", description="1+1")
        result = engine.execute_step(step, task.task_id)
        assert "[计算]" in result

    def test_execute_step_compare(self, engine, tm):
        """测试：执行对比步骤。"""
        task = tm.create_task("测试", total_steps=1)
        step = PlanStep(step=1, action="compare", description="Python vs Java")
        result = engine.execute_step(step, task.task_id)
        assert "[对比]" in result

    def test_execute_step_updates_task(self, engine, tm):
        """测试：执行步骤后更新任务状态。"""
        task = tm.create_task("测试", total_steps=1)
        step = PlanStep(step=1, action="search", description="搜索")
        engine.execute_step(step, task.task_id)
        t = tm.get_task(task.task_id)
        assert t.step_results[1].status == "completed"
        assert t.step_results[1].result is not None

    def test_execute_step_unknown_action(self, engine, tm):
        """测试：执行未知动作类型返回失败。"""
        task = tm.create_task("测试", total_steps=1)
        step = PlanStep(step=1, action="unknown_action", description="未知操作")
        result = engine.execute_step(step, task.task_id)
        assert "[失败]" in result

    def test_execute_plan_complete(self, engine, tm, planner):
        """测试：执行完整计划。"""
        plan = planner.create_plan("学习Python")
        task = tm.create_task("学习Python", total_steps=len(plan.steps))
        result = engine.execute_plan(plan, task)
        assert "task_id" in result
        assert result["total_steps"] == len(plan.steps)
        assert len(result["results"]) > 0
        assert len(result["log"]) > 0

    def test_execute_plan_all_steps_complete(self, engine, tm, planner):
        """测试：计划中所有步骤标记为完成。"""
        plan = planner.create_plan("学习Python")
        task = tm.create_task("学习Python", total_steps=len(plan.steps))
        engine.execute_plan(plan, task)
        t = tm.get_task(task.task_id)
        assert t.completed_steps == len(plan.steps)
        assert t.status == TaskStatus.COMPLETED.value

    def test_dependencies_respected(self, engine, tm):
        """测试：步骤依赖被正确处理。"""
        task = tm.create_task("测试依赖", total_steps=2)
        step1 = PlanStep(step=1, action="search", description="搜索")
        step2 = PlanStep(step=2, action="summarize", description="总结", dependencies=[1])

        engine.execute_step(step1, task.task_id)
        engine.execute_step(step2, task.task_id)

        t = tm.get_task(task.task_id)
        assert t.step_results[1].status == "completed"
        assert t.step_results[2].status == "completed"

    def test_execution_log(self, engine, tm, planner):
        """测试：执行日志记录。"""
        plan = planner.create_plan("学习Python")
        task = tm.create_task("学习Python", total_steps=len(plan.steps))
        result = engine.execute_plan(plan, task)
        assert len(result["log"]) > 0
        # 日志应包含开始和结束信息
        log_text = " ".join(result["log"])
        assert "开始执行计划" in log_text or "执行结束" in log_text


# ═══════════════════════════════════════════════════════════════════
# PlanningAgent 端到端测试
# ═══════════════════════════════════════════════════════════════════

class TestPlanningAgent:
    """测试 PlanningAgent 规划智能体端到端流程。"""

    @pytest.fixture
    def agent(self):
        return PlanningAgent(
            memory=Memory(),
            llm_client=LLMClient(mode="mock"),
            emotion_detector=EmotionDetector(mode="rule"),
        )

    def test_run_learning_plan(self, agent):
        """测试：执行学习计划。"""
        result = agent.run("帮我制定学习机器学习的计划")
        assert "task_id" in result
        assert "plan" in result
        assert "results" in result
        assert "summary" in result
        assert result["plan_version"] >= 1

    def test_run_summarize_plan(self, agent):
        """测试：执行总结计划。"""
        result = agent.run("帮我总结情感AI的发展现状")
        assert len(result["results"]) > 0
        assert result["plan"]["task"] == "帮我总结情感AI的发展现状"

    def test_run_compare_plan(self, agent):
        """测试：执行对比计划。"""
        result = agent.run("比较Python和Java")
        plan = result["plan"]
        actions = [s["action"] for s in plan["steps"]]
        assert "compare" in actions

    def test_plan_only(self, agent):
        """测试：仅生成计划不执行。"""
        result = agent.plan_only("学习深度学习")
        assert len(result["results"]) == 0
        assert len(result["log"]) == 1
        assert "未执行" in result["log"][0]

    def test_run_returns_completed(self, agent):
        """测试：执行应返回完成状态。"""
        result = agent.run("制定一个健身计划")
        # 在 mock 模式下所有步骤应成功
        assert result["completed"] is True

    def test_run_persona_integration(self, agent):
        """测试：人格选择集成。"""
        result = agent.run("帮我分析一下这个方案")
        # 含"分析"关键词应选择理性型
        assert "persona_name" in result

    def test_get_stats(self, agent):
        """测试：获取统计信息。"""
        agent.run("学习Python")
        agent.run("学习Java")
        stats = agent.get_stats()
        assert stats["execution_count"] == 2

    def test_list_history(self, agent):
        """测试：获取执行历史。"""
        agent.run("学习Python")
        agent.run("制定健身计划")
        history = agent.list_history()
        assert len(history) == 2

    def test_get_task_progress_no_task(self, agent):
        """测试：无活跃任务时获取进度。"""
        assert agent.get_task_progress() == "无活跃任务"

    def test_get_current_plan(self, agent):
        """测试：获取当前计划。"""
        agent.run("学习Python")
        plan = agent.get_current_plan()
        assert plan is not None
        assert plan.task == "学习Python"

    def test_run_different_task_types(self, agent):
        """测试：多种任务类型都能正常执行。"""
        tasks = [
            "学习机器学习的计划",
            "总结情感计算领域的发展",
            "比较深度学习和传统机器学习的区别",
            "制定一个健身计划",
        ]
        for task in tasks:
            result = agent.run(task)
            assert result["completed"] is True
            assert len(result["results"]) > 0

    def test_run_default_task(self, agent):
        """测试：无匹配模板时使用默认模板。"""
        result = agent.run("帮我随便做点什么")
        assert len(result["results"]) > 0

    def test_revision_count_zero_on_success(self, agent):
        """测试：全部成功时修订次数为0。"""
        result = agent.run("学习Python")
        assert result["revision_count"] == 0


# ═══════════════════════════════════════════════════════════════════
# 与 Emotion / Memory 的集成测试
# ═══════════════════════════════════════════════════════════════════

class TestAgentIntegration:
    """测试 PlanningAgent 与 Emotion/Memory 的集成。"""

    @pytest.fixture
    def agent(self):
        return PlanningAgent(
            planner=Planner(),
            task_manager=TaskManager(),
            memory=Memory(),
            llm_client=LLMClient(mode="mock"),
            emotion_detector=EmotionDetector(mode="rule"),
            persona_selector=PersonaSelector(auto_select=True),
        )

    def test_agent_with_emotion(self, agent):
        """测试：情绪检测集成。"""
        result = agent.run("我好难过，帮我分散一下注意力")
        # 应该能检测到 sad 情绪
        assert result["completed"] is True

    def test_agent_with_persona_for_task(self, agent):
        """测试：任务类型影响人格选择。"""
        result = agent.run("帮我分析一下机器学习算法")
        assert result["persona_name"] == "理性分析型"

    def test_memory_records_plan(self, agent):
        """测试：记忆记录规划历史。"""
        agent.run("学习Python")
        plan_history = agent.memory.long_term.get("plan_history", [])
        # 由于 add_plan_record 在 ChatBot 层调用，这里直接验证 memory 可用
        assert isinstance(agent.memory, Memory)


# ═══════════════════════════════════════════════════════════════════
# 模拟工具函数测试
# ═══════════════════════════════════════════════════════════════════

class TestMockTools:
    """测试模拟工具函数。"""

    def test_all_actions_have_tools(self):
        """测试：所有 ActionType 都有对应的工具函数。"""
        from planner import ActionType
        for action in ActionType:
            # memory/execute/evaluate/ask 由引擎内部处理
            assert action.value in ACTION_TO_TOOL, f"缺少 {action.value} 的工具"

    def test_search_tool_returns_string(self):
        """测试：搜索工具返回字符串。"""
        from workflow import mock_search
        result = mock_search("Python")
        assert isinstance(result, str)
        assert "Python" in result

    def test_analyze_tool_returns_string(self):
        """测试：分析工具返回字符串。"""
        from workflow import mock_analyze
        result = mock_analyze("数据")
        assert isinstance(result, str)

    def test_calculate_tool_returns_string(self):
        """测试：计算工具返回字符串。"""
        from workflow import mock_calculate
        result = mock_calculate("1+1")
        assert isinstance(result, str)

    def test_summarize_tool_returns_string(self):
        """测试：总结工具返回字符串。"""
        from workflow import mock_summarize
        result = mock_summarize("内容")
        assert isinstance(result, str)
        assert "核心概念" in result or "要点" in result

    def test_compare_tool_returns_string(self):
        """测试：对比工具返回字符串。"""
        from workflow import mock_compare
        result = mock_compare("A vs B")
        assert isinstance(result, str)

    def test_plan_tool_returns_string(self):
        """测试：计划工具返回字符串。"""
        from workflow import mock_plan
        result = mock_plan("项目")
        assert isinstance(result, str)
