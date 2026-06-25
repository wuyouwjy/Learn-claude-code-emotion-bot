# s09 — 规划情感智能体（Planning Emotional Agent）

在 s08 多模态情感智能体的基础上，新增**自主任务规划能力**。

## 核心能力

- ✅ **任务拆解**（Task Decomposition）：自动将复杂任务分解为可执行步骤
- ✅ **计划生成**（Plan Generation）：基于规则模板生成结构化执行计划
- ✅ **工作流执行**（Workflow Execution）：按序执行计划，调用工具/记忆/LLM
- ✅ **动态修订**（Plan Revision）：根据执行结果自动调整计划
- ✅ **状态追踪**（Task Tracking）：全程记录任务状态和执行进度

## 架构

```text
PlanningAgent（协调中枢）
├── Planner（决策者）        → 任务拆解 + 计划生成 + 动态修订
├── TaskManager（管理者）    → 任务生命周期管理 + 进度追踪
└── WorkflowEngine（执行者） → 步骤执行 + 工具调度 + 错误处理
```

## 快速开始

```bash
# Mock 模式
python s09_planner_agent/app/main.py

# 运行测试
pytest s09_planner_agent/tests/ -v
```

## 对话模式

- 直接输入 → 普通文本对话
- `!plan <任务>` → 规划式对话（拆解任务并执行）
- `!plan-only <任务>` → 仅生成计划预览
- `!task status` → 查看任务进度
- `!task history` → 查看任务历史

## 示例

```
你：!plan 帮我制定学习机器学习的计划

📌 计划：v1
   步骤数：4
   ✅ 步骤1：搜索机器学习的基础知识和学习路线
   ✅ 步骤2：分析整理知识体系和学习路径
   ✅ 步骤3：制定具体的学习计划和里程碑
   ✅ 步骤4：生成学习总结和资源推荐
📊 状态：✅ 全部完成
```
