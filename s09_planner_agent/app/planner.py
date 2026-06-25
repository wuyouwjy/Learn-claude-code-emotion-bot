"""
s09_planner_agent — Planner 模块（规划器）

核心职责：
  - 理解复杂任务
  - 自动拆解任务（Task Decomposition）
  - 生成结构化执行计划
  - 根据执行结果动态调整计划（Plan Revision）

设计原则：
  - 纯 Python 实现，不依赖 LangGraph / CrewAI 等外部框架
  - 基于规则 + 模板的计划生成（mock 模式），预留 LLM 驱动接口
  - 计划以 JSON 结构化表示，便于序列化和追溯

计划结构示例：
    [
        {
            "step": 1,
            "action": "search",
            "description": "搜索情感AI相关论文",
            "status": "pending",
            "result": null,
            "dependencies": []
        },
        ...
    ]
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Optional


# ═══════════════════════════════════════════════════════════════════════
# 数据模型
# ═══════════════════════════════════════════════════════════════════════

class StepStatus(str, Enum):
    """计划步骤的执行状态。"""
    PENDING = "pending"        # 待执行
    RUNNING = "running"        # 执行中
    COMPLETED = "completed"    # 已完成
    FAILED = "failed"          # 执行失败
    SKIPPED = "skipped"        # 已跳过


class ActionType(str, Enum):
    """计划步骤的动作类型。"""
    SEARCH = "search"          # 搜索/检索信息
    ANALYZE = "analyze"        # 分析/推理
    CALCULATE = "calculate"    # 计算
    SUMMARIZE = "summarize"    # 总结/归纳
    COMPARE = "compare"        # 比较/对比
    PLAN = "plan"              # 制定子计划
    EXECUTE = "execute"        # 执行操作
    EVALUATE = "evaluate"      # 评估/检查
    MEMORY = "memory"          # 记忆操作（读取/写入）
    ASK = "ask"                # 向用户提问/确认


@dataclass
class PlanStep:
    """计划中的一个步骤。

    Attributes:
        step: 步骤序号（从 1 开始）。
        action: 动作类型。
        description: 步骤描述（中文，面向用户可读）。
        status: 当前执行状态。
        result: 执行结果（字符串或 None）。
        dependencies: 依赖的前置步骤序号列表。
        metadata: 附加元数据（如预估耗时、优先级等）。
    """
    step: int
    action: str
    description: str
    status: str = "pending"
    result: Optional[str] = None
    dependencies: list[int] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """序列化为字典。"""
        return {
            "step": self.step,
            "action": self.action,
            "description": self.description,
            "status": self.status,
            "result": self.result,
            "dependencies": self.dependencies,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PlanStep":
        """从字典反序列化。"""
        return cls(
            step=data["step"],
            action=data.get("action", "execute"),
            description=data.get("description", ""),
            status=data.get("status", "pending"),
            result=data.get("result"),
            dependencies=data.get("dependencies", []),
            metadata=data.get("metadata", {}),
        )


@dataclass
class Plan:
    """完整的执行计划。

    Attributes:
        task: 用户原始任务描述。
        steps: 步骤列表。
        created_at: 创建时间。
        version: 计划版本号（每次修订递增）。
    """
    task: str
    steps: list[PlanStep]
    created_at: str = ""
    version: int = 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "task": self.task,
            "steps": [s.to_dict() for s in self.steps],
            "created_at": self.created_at,
            "version": self.version,
        }

    def to_json(self) -> str:
        """序列化为 JSON 字符串。"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Plan":
        return cls(
            task=data.get("task", ""),
            steps=[PlanStep.from_dict(s) for s in data.get("steps", [])],
            created_at=data.get("created_at", ""),
            version=data.get("version", 1),
        )

    @classmethod
    def from_json(cls, json_str: str) -> "Plan":
        return cls.from_dict(json.loads(json_str))


# ═══════════════════════════════════════════════════════════════════════
# 任务模板库（Rule-based Task Decomposition）
# ═══════════════════════════════════════════════════════════════════════

# 常见任务类型的分解模板
TASK_TEMPLATES: dict[str, list[dict[str, Any]]] = {
    # ── 学习类 ──
    "学习": [
        {"action": "search", "description": "搜索【{topic}】的基础知识和学习路线"},
        {"action": "analyze", "description": "分析整理知识体系和学习路径"},
        {"action": "plan", "description": "制定具体的学习计划和里程碑"},
        {"action": "summarize", "description": "生成学习总结和资源推荐"},
    ],
    "入门": [
        {"action": "search", "description": "了解【{topic}】的基本概念和定义"},
        {"action": "analyze", "description": "梳理核心知识模块"},
        {"action": "plan", "description": "规划从零到入门的学习步骤"},
        {"action": "summarize", "description": "输出入门学习路线图"},
    ],

    # ── 总结/调研类 ──
    "总结": [
        {"action": "search", "description": "搜索【{topic}】的相关资料和信息"},
        {"action": "analyze", "description": "整理和归类收集到的信息"},
        {"action": "summarize", "description": "生成结构化的总结报告"},
    ],
    "调研": [
        {"action": "search", "description": "广泛搜索【{topic}】的现状和发展趋势"},
        {"action": "compare", "description": "对比不同来源和观点"},
        {"action": "analyze", "description": "分析优劣和趋势"},
        {"action": "summarize", "description": "输出调研报告"},
    ],
    "发展": [
        {"action": "search", "description": "搜索【{topic}】的历史发展脉络"},
        {"action": "analyze", "description": "分析关键里程碑和技术突破"},
        {"action": "compare", "description": "对比不同阶段的特点"},
        {"action": "summarize", "description": "输出发展现状总结"},
    ],

    # ── 计算/分析类 ──
    "计算": [
        {"action": "analyze", "description": "分析计算需求和已知条件"},
        {"action": "calculate", "description": "执行核心计算"},
        {"action": "evaluate", "description": "验证计算结果"},
        {"action": "summarize", "description": "输出计算结果和说明"},
    ],

    # ── 制定计划类 ──
    "计划": [
        {"action": "ask", "description": "明确用户的目标和约束条件"},
        {"action": "analyze", "description": "分析可行方案"},
        {"action": "plan", "description": "制定详细的执行计划"},
        {"action": "evaluate", "description": "评估计划的风险和可行性"},
        {"action": "summarize", "description": "输出最终计划和建议"},
    ],
    "制定": [
        {"action": "search", "description": "收集相关信息作为决策依据"},
        {"action": "analyze", "description": "分析各种选项的优劣"},
        {"action": "plan", "description": "制定具体方案和时间表"},
        {"action": "summarize", "description": "输出完整的计划文档"},
    ],

    # ── 比较类 ──
    "比较": [
        {"action": "search", "description": "收集【{topic}】各方案/选项的详细信息"},
        {"action": "analyze", "description": "确定比较维度和标准"},
        {"action": "compare", "description": "逐维度对比分析"},
        {"action": "summarize", "description": "输出对比结论和推荐"},
    ],
    "对比": [
        {"action": "search", "description": "收集各方信息"},
        {"action": "compare", "description": "多维度对比分析"},
        {"action": "summarize", "description": "输出对比结果和建议"},
    ],

    # ── 推荐类 ──
    "推荐": [
        {"action": "ask", "description": "了解用户的偏好和需求"},
        {"action": "search", "description": "搜索候选选项"},
        {"action": "compare", "description": "对比和筛选"},
        {"action": "summarize", "description": "给出个性化推荐"},
    ],

    # ── 通用任务 ──
    "怎么做": [
        {"action": "search", "description": "搜索【{task}】的方法和步骤"},
        {"action": "analyze", "description": "整理关键步骤和要点"},
        {"action": "plan", "description": "制定可执行的行动计划"},
        {"action": "summarize", "description": "输出操作指南"},
    ],

    # ── 默认通用模板 ──
    "default": [
        {"action": "analyze", "description": "理解任务：{task}"},
        {"action": "plan", "description": "制定执行计划"},
        {"action": "execute", "description": "逐步执行计划"},
        {"action": "summarize", "description": "汇总执行结果"},
    ],
}

# 关键词 → 模板的映射优先级
KEYWORD_PRIORITY = [
    "学习", "入门", "总结", "调研", "发展",
    "比较", "对比", "计算", "推荐", "制定", "计划",
    "怎么做",
]


class Planner:
    """任务规划器。

    负责：
      - 理解用户输入的复杂任务
      - 将任务拆解为可执行的步骤序列
      - 生成结构化的执行计划
      - 根据执行反馈动态修订计划

    使用方式：
        planner = Planner()
        plan = planner.create_plan("帮我制定一个学习机器学习的计划")
        # plan.steps 包含所有步骤

    Attributes:
        templates: 任务分解模板字典。
    """

    def __init__(self, templates: Optional[dict[str, list[dict[str, Any]]]] = None) -> None:
        """初始化规划器。

        Args:
            templates: 自定义任务模板。为 None 时使用内置 TASK_TEMPLATES。
        """
        self.templates: dict[str, list[dict[str, Any]]] = (
            templates if templates is not None else TASK_TEMPLATES
        )

    # ── 核心 API ──────────────────────────────────────────────────

    def create_plan(self, task: str, context: Optional[dict[str, Any]] = None) -> Plan:
        """根据任务描述创建执行计划。

        核心流程：
          1. 匹配任务关键词 → 选择模板
          2. 基于模板生成步骤序列
          3. 填充任务变量
          4. 返回结构化的 Plan 对象

        Args:
            task: 用户的任务描述（自然语言）。
            context: 可选的上下文信息（如用户画像、历史记忆等）。

        Returns:
            Plan: 包含完整步骤序列的执行计划。
        """
        from datetime import datetime

        # 1. 匹配模板
        template_key = self._match_template(task)
        template_steps = self.templates.get(template_key, self.templates["default"])

        # 2. 提取主题词
        topic = self._extract_topic(task)

        # 3. 生成步骤
        steps: list[PlanStep] = []
        for i, tpl in enumerate(template_steps, start=1):
            description = tpl["description"].format(task=task, topic=topic)
            step = PlanStep(
                step=i,
                action=tpl["action"],
                description=description,
                status="pending",
                dependencies=tpl.get("dependencies", []),
                metadata=tpl.get("metadata", {}),
            )
            steps.append(step)

        # 4. 如果提供了上下文，补充记忆相关的步骤
        if context:
            self._enrich_with_context(steps, context)

        return Plan(
            task=task,
            steps=steps,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            version=1,
        )

    def revise_plan(
        self,
        plan: Plan,
        feedback: dict[str, Any],
    ) -> Plan:
        """根据执行反馈修订计划。

        修订策略：
          - 失败的步骤 → 分析失败原因，插入补救步骤
          - 部分完成 → 调整剩余步骤
          - 新增需求 → 追加步骤

        Args:
            plan: 原始计划。
            feedback: 执行反馈，包含步骤执行结果和状态。

        Returns:
            Plan: 修订后的新计划（版本号 +1）。
        """
        from datetime import datetime

        # 创建计划的深拷贝
        new_steps: list[PlanStep] = []
        step_offset = 0  # 因为插入步骤导致的序号偏移

        for i, step in enumerate(plan.steps):
            # 获取该步骤的反馈
            step_fb = feedback.get("step_results", {}).get(str(step.step), {})
            fb_status = step_fb.get("status", step.status)

            if fb_status == StepStatus.FAILED.value:
                # 步骤失败 → 保留原步骤（标记失败），插入补救步骤
                failed_step = PlanStep(
                    step=step.step + step_offset,
                    action=step.action,
                    description=step.description,
                    status="failed",
                    result=step_fb.get("result", step.result),
                    dependencies=step.dependencies,
                    metadata=step.metadata,
                )
                new_steps.append(failed_step)

                # 分析失败原因并插入补救步骤
                error_msg = step_fb.get("error", "未知错误")
                retry_step = PlanStep(
                    step=step.step + step_offset + 1,
                    action="analyze",
                    description=f"分析失败原因并重试：{error_msg[:50]}",
                    status="pending",
                    dependencies=[step.step],
                    metadata={"is_revision": True, "original_step": step.step},
                )
                new_steps.append(retry_step)
                step_offset += 2
            else:
                # 正常步骤 → 更新状态
                updated_step = PlanStep(
                    step=step.step + step_offset,
                    action=step.action,
                    description=step.description,
                    status=fb_status if fb_status != "pending" else step.status,
                    result=step_fb.get("result", step.result),
                    dependencies=step.dependencies,
                    metadata=step.metadata,
                )
                new_steps.append(updated_step)
                step_offset += 1

        # 重新编号所有步骤
        for idx, s in enumerate(new_steps, start=1):
            s.step = idx

        return Plan(
            task=plan.task,
            steps=new_steps,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            version=plan.version + 1,
        )

    # ── 私有方法 ──────────────────────────────────────────────────

    def _match_template(self, task: str) -> str:
        """根据任务文本匹配最合适的模板。

        按 KEYWORD_PRIORITY 顺序匹配，返回第一个命中的模板键。

        Args:
            task: 用户任务文本。

        Returns:
            str: 模板键名。
        """
        for keyword in KEYWORD_PRIORITY:
            if keyword in task:
                return keyword
        return "default"

    def _extract_topic(self, task: str) -> str:
        """从任务文本中提取核心主题词。

        使用简单的规则匹配：
          - "学习X" → X
          - "X的发展" → X
          - "总结X" → X
          - 否则返回整个任务文本

        Args:
            task: 用户任务文本。

        Returns:
            str: 提取的主题词。
        """
        # 匹配常见模式
        patterns = [
            (r"学习(.+?)(?:的|计划|路线|方法|资料|资源|路径|$)"),
            (r"了解(.+?)(?:的|知识|原理|概念|基础|$)"),
            (r"(?:总结|调研|研究)(.+?)(?:的|现状|发展|趋势|报告|$)"),
            (r"搜索(.+?)(?:的|相关|信息|资料|$)"),
            (r"(?:比较|对比)(.+?)(?:和|与|的|区别|优劣|$)"),
            (r"推荐(.+?)(?:的|给我|一些|$)"),
        ]

        for pattern in patterns:
            match = re.search(pattern, task)
            if match:
                topic = match.group(1).strip()
                if topic and len(topic) > 1:
                    return topic

        # 尝试提取 "关于X" 或 "X相关"
        if "关于" in task:
            idx = task.find("关于") + 2
            rest = task[idx:].strip()
            # 截取到下一个标点或关键词
            for sep in ["的", "信息", "资料", "内容", "问题"]:
                if sep in rest:
                    rest = rest[:rest.find(sep)]
            if rest.strip():
                return rest.strip()

        # 默认返回任务本身（截断长度）
        return task[:30] if len(task) > 30 else task

    def _enrich_with_context(
        self, steps: list[PlanStep], context: dict[str, Any]
    ) -> None:
        """根据上下文信息丰富步骤。

        如果上下文中有用户画像或记忆，在计划开头插入记忆检索步骤。

        Args:
            steps: 步骤列表（会被原地修改）。
            context: 上下文信息。
        """
        # 如果有用户画像，在开头添加记忆检索步骤
        user_profile = context.get("user_profile", {})
        if user_profile and (user_profile.get("name") or user_profile.get("preferences")):
            memory_step = PlanStep(
                step=0,  # 临时编号，外部会重新编号
                action="memory",
                description="检索用户画像和历史偏好",
                status="pending",
                metadata={"auto": True},
            )
            steps.insert(0, memory_step)

    # ── 辅助方法 ──────────────────────────────────────────────────

    @staticmethod
    def validate_plan(plan: Plan) -> tuple[bool, str]:
        """验证计划的合理性。

        检查项：
          - 步骤列表不为空
          - 步骤编号连续
          - 依赖步骤不存在循环
          - 每个步骤有 description

        Args:
            plan: 待验证的计划。

        Returns:
            (is_valid, error_message): 验证结果。
        """
        if not plan.steps:
            return False, "计划步骤列表为空"

        # 检查步骤编号
        for i, step in enumerate(plan.steps, start=1):
            if step.step != i:
                return False, f"步骤编号不连续：期望 {i}，实际 {step.step}"

        # 检查依赖（简单循环检测）
        for step in plan.steps:
            for dep in step.dependencies:
                if dep >= step.step:
                    return False, f"步骤 {step.step} 依赖了后续步骤 {dep}（可能形成循环）"
                if dep < 1:
                    return False, f"步骤 {step.step} 依赖了无效步骤 {dep}"

        # 检查描述
        for step in plan.steps:
            if not step.description or not step.description.strip():
                return False, f"步骤 {step.step} 缺少描述"

        return True, "计划验证通过"

    @staticmethod
    def save_plan(plan: Plan, filepath: str) -> None:
        """将计划保存为 JSON 文件。

        Args:
            plan: 要保存的计划。
            filepath: 目标文件路径。
        """
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(plan.to_json(), encoding="utf-8")

    @staticmethod
    def load_plan(filepath: str) -> Plan:
        """从 JSON 文件加载计划。

        Args:
            filepath: JSON 文件路径。

        Returns:
            Plan: 加载的计划对象。
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"计划文件不存在：{filepath}")
        return Plan.from_json(path.read_text(encoding="utf-8"))
