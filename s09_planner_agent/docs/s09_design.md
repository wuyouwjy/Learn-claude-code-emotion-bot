# s09_planner_agent — 规划情感智能体

> 将系统从"被动响应式 Agent"升级为"自主规划式 Agent"

---

## 1. 本阶段升级内容

### s08 → s09 的跨越

| 维度 | s08（多模态情感智能体） | s09（规划情感智能体） |
|------|----------------------|---------------------|
| **核心定位** | 感知 + 响应 | 感知 + 规划 + 执行 |
| **对话模式** | 一问一答 | 任务拆解 + 多步执行 |
| **任务能力** | 单轮工具调用 | 多步骤工作流编排 |
| **决策机制** | LLM 直接回复 | Planner 规划 → WorkflowEngine 执行 |
| **错误处理** | 简单重试 | 失败分析 + 计划修订（Plan Revision） |
| **状态管理** | 无 | TaskManager 全生命周期跟踪 |

### 核心升级

```
Reactive Agent              Planning Agent
     │                            │
     ├─ 接收输入                  ├─ 理解任务
     ├─ 直接回复          →       ├─ 拆解任务（Task Decomposition）
     └─ （一问一答）              ├─ 制定计划（Plan Generation）
                                  ├─ 按序执行（Workflow Execution）
                                  ├─ 记录状态（Task Tracking）
                                  └─ 动态修订（Plan Revision）
```

---

## 2. 架构升级

### 系统架构图

```text
┌─────────────────────────────────────────────────────┐
│                  PlanningAgent                      │
│  ┌───────────┐  ┌────────────┐  ┌───────────────┐  │
│  │  Planner  │  │TaskManager │  │WorkflowEngine │  │
│  │  (决策者)  │  │  (管理者)   │  │   (执行者)    │  │
│  └─────┬─────┘  └─────┬──────┘  └───────┬───────┘  │
│        │              │                  │          │
│  ┌─────┴──────────────┴──────────────────┴───────┐  │
│  │           已有模块（继承 s08）                   │  │
│  │  Emotion │ Persona │ Memory │ LLM │ Multimodal │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

### 数据流

```text
User Input
    │
    ▼
EmotionDetector.detect()     ← 情绪感知
    │
    ▼
Planner.create_plan()        ← 任务拆解 + 计划生成
    │
    ▼
Plan { steps: [...] }        ← 结构化计划
    │
    ▼
TaskManager.create_task()    ← 任务注册
    │
    ▼
WorkflowEngine.execute_plan() ← 步骤执行
    │
    ├─ Tool: search / analyze / summarize / ...
    ├─ Memory: retrieve / update
    ├─ LLM: chat（可选）
    │
    ▼
Result Evaluation            ← 结果评估
    │
    ├─ 全部完成 → 返回结果
    └─ 有失败 → Planner.revise_plan() → 重新执行
```

---

## 3. Planner 设计

### 3.1 任务分解（Task Decomposition）

Planner 使用**基于模板的规则引擎**进行任务分解：

```python
# 模板示例
TASK_TEMPLATES = {
    "学习": [
        {"action": "search",    "description": "搜索{topic}的基础知识"},
        {"action": "analyze",   "description": "分析整理知识体系"},
        {"action": "plan",      "description": "制定学习计划"},
        {"action": "summarize", "description": "生成学习总结"},
    ],
    "总结": [
        {"action": "search",    "description": "搜索{topic}相关资料"},
        {"action": "analyze",   "description": "整理归类信息"},
        {"action": "summarize", "description": "生成结构化总结"},
    ],
    # ... 更多模板
}
```

### 3.2 模板匹配策略

1. **关键词优先级匹配**：按 `KEYWORD_PRIORITY` 列表顺序匹配
2. **主题词提取**：正则提取任务中的核心主题词
3. **默认回退**：无匹配时使用通用模板（analyze → plan → execute → summarize）

### 3.3 动态规划（Dynamic Planning）

- **Plan Revision**：步骤失败时自动分析原因并插入补救步骤
- **版本管理**：每次修订递增版本号
- **依赖管理**：步骤间可设置前置依赖

### 3.4 计划结构

```json
{
    "task": "帮我制定学习机器学习的计划",
    "steps": [
        {
            "step": 1,
            "action": "search",
            "description": "搜索机器学习的基础知识",
            "status": "pending",
            "result": null,
            "dependencies": [],
            "metadata": {}
        }
    ],
    "version": 1
}
```

---

## 4. WorkflowEngine 设计

### 4.1 计划执行

WorkflowEngine 按序执行计划中的步骤，支持：

- **顺序执行**：步骤按编号依次执行
- **依赖检查**：当前步骤的前置依赖必须已满足
- **工具调度**：根据 `action` 类型路由到对应工具函数
- **错误重试**：每个步骤最多重试 N 次
- **执行日志**：完整的执行过程记录

### 4.2 工具编排（Tool Orchestration）

```text
action → tool 映射：
  search    → mock_search()     模拟搜索
  analyze   → mock_analyze()    模拟分析
  calculate → mock_calculate()  模拟计算
  summarize → mock_summarize()  模拟总结
  compare   → mock_compare()    模拟对比
  plan      → mock_plan()       模拟制定计划
  memory    → 调用 Memory 模块
  execute   → 内部执行
  evaluate  → 内部评估
  ask       → 向用户询问
```

### 4.3 记忆集成（Memory Integration）

- 执行前：检索用户画像和历史规划记录
- 执行中：记录步骤结果和中间产物
- 执行后：保存规划历史（plan_history）

---

## 5. Planner 与 Agent 的区别

### Agent（执行者）

Agent 是**"怎么做的"**：
- 接收指令 → 调用工具 → 返回结果
- 关注单步操作的执行
- 被动响应

### Planner（决策者）

Planner 是**"做什么、按什么顺序做"**：
- 理解目标 → 拆解步骤 → 制定计划 → 动态调整
- 关注全局策略和路径规划
- 主动规划

### 协作关系

```text
Planner（大脑）    →  决定"先做什么，后做什么"
    ↓
Agent（双手）      →  执行"怎么做每一步"
    ↓
TaskManager（笔记本）→ 记录"做到了哪里，结果如何"
```

---

## 6. 扩展规划

### 技术路线图

```text
s01 → rule-based        （规则匹配）
s02 → llm chatbot       （大模型对话）
s03 → emotion-aware     （情绪感知）
s04 → persona system    （人格系统）
s05 → memory system     （长期记忆）
s06 → agent system      （工具调用）
s07 → proactive agent   （主动陪伴）
s08 → multimodal agent  （多模态）
s09 → planner agent     （自主规划）★ 当前
s10 → digital human     （数字人）
s11 → embodied agent    （具身智能）
s12 → multi-agent       （多智能体社会）
```

### s10：Digital Human Agent（数字人智能体）

- 3D 虚拟形象渲染
- 语音驱动的口型同步
- 表情和动作生成
- 实时交互

### s11：Embodied Agent（具身智能体）

- 机器人控制接口
- 物理世界感知
- 空间导航
- 物体操作

### s12：Multi-Agent Society（多智能体社会）

- 多 Agent 协作
- 角色分工
- 通信协议
- 群体决策

---

## 运行

```bash
# Mock 模式（默认）
python s09_planner_agent/app/main.py

# API 模式
python s09_planner_agent/app/main.py --api

# 运行测试
pytest s09_planner_agent/tests/ -v

# 运行所有阶段测试
pytest s01*/tests s02*/tests s03*/tests s04*/tests s05*/tests s06*/tests s07*/tests s08*/tests s09*/tests -q
```
