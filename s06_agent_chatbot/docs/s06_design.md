# s06_agent_chatbot — 设计文档

## 1. 本阶段升级内容

### s05 → s06 核心变化

| 维度 | s05（Memory Chatbot） | s06（Agent Chatbot） |
|------|----------------------|----------------------|
| **能力范围** | 对话 + 记忆 | 对话 + 记忆 + 工具调用 |
| **决策机制** | 直接 LLM | Agent 决策（工具 or LLM） |
| **核心新增** | — | `agent_core.py` + `tools/` |
| **计算能力** | 无 | ✅ AST 安全计算 |
| **搜索能力** | 无 | ✅ 内置知识库搜索 |
| **记忆查询** | 隐式注入 prompt | ✅ 显式工具查询 |

### 升级策略

```
s05:  User → Emotion → Persona → Memory → LLM → Response → Memory Update

s06:  User → Emotion → Persona → Memory → Agent Decision
              ├── tool:calculator → 计算
              ├── tool:search → 搜索
              ├── tool:memory → 记忆查询
              └── direct_llm → LLM 生成
              ↓
           Response → Memory Update
```

## 2. 架构升级

### s06 完整架构

```text
                        ┌──────────────────────────────┐
                        │        Agent Controller       │
                        │  ┌────────────────────────┐   │
                        │  │ Tool Registry           │   │
                        │  │ calculator | search     │   │
                        │  │           | memory      │   │
                        │  └────────────────────────┘   │
                        │  ┌────────────────────────┐   │
                        │  │ Decision Engine         │   │
                        │  │ rule-based keyword      │   │
                        │  │ matching → tool route   │   │
                        │  └────────────────────────┘   │
                        └──────────────┬───────────────┘
                                       │
User → Emotion → Persona → Memory → Agent → [Tool | LLM] → Response
```

## 3. Tool System 设计

### 3.1 Tool 接口规范

每个工具必须实现：

| 方法 | 说明 |
|------|------|
| `match(text) → bool` | 判断用户输入是否匹配该工具 |
| `execute(param) → str` | 执行工具并返回结果 |
| `extract_query(text) → str`（可选） | 从用户输入提取参数 |

### 3.2 内置工具

| 工具 | 触发条件 | 功能 |
|------|---------|------|
| **calculator** | 包含数字+运算符 | AST 安全求值数学表达式 |
| **search** | "搜索/什么是/查" | 内置知识库搜索（模拟） |
| **memory** | "记得/记忆/之前" | 查询用户画像/情绪史/事件 |

### 3.3 Calculator 安全设计

使用 Python `ast` 模块白名单求值：
- 仅允许 `+ - * / // % **` 操作符
- 仅允许 `abs/round/max/min/sqrt/pow` 函数
- 禁止任意代码执行

### 3.4 工具扩展

```python
class MyNewTool:
    name = "my_tool"

    @classmethod
    def match(cls, text: str) -> bool:
        return "触发词" in text

    @classmethod
    def execute(cls, query: str) -> str:
        return "执行结果"

# 注册到 Agent
agent.register("my_tool", MyNewTool)
```

## 4. Agent 决策机制

### 4.1 规则路由（当前实现）

```text
优先级顺序（从高到低）：
  1. calculator  — 检测数字+运算符
  2. search      — 检测搜索关键词
  3. memory      — 检测记忆关键词
  4. direct_llm  — 默认
```

### 4.2 LLM 路由（预留扩展）

当前 `decide()` 使用规则匹配。预留 LLM-based 路由接口：

```python
def decide_llm(self, text: str) -> str:
    """使用 LLM 判断意图（预留）"""
    tools_desc = "\n".join(f"- {t['name']}: {t['description']}" for t in self.list_tools())
    prompt = f"""
可用的工具：
{tools_desc}

用户输入：{text}

请决定：使用哪个工具？如果不需要工具，回答 "none"。
只回答工具名称或 "none"。
"""
    result = self.llm.chat(prompt).strip().lower()
    ...
```

## 5. Memory + Tool + Agent 协同

| 组件 | 角色 | 关系 |
|------|------|------|
| **Memory** | 信息存储 | Agent 通过 memory_tool 查询 |
| **Tool** | 外部能力扩展 | Agent 的路由目标 |
| **Agent** | 决策中心 | 协调 Memory + Tools + LLM |

**协同示例：**
> 用户："帮我算一下 256*3，然后搜索一下大模型"
> → Emotion: neutral
> → Persona: 温柔陪伴型
> → Memory: 用户叫小明，偏好编程
> → Agent: 检测到计算+搜索，但单轮只处理第一个匹配的工具
> → Tool: calculator → "768"
> → LLM: "小明，256×3 = 768。要不要我帮你搜索大模型的信息呢？"

## 6. 扩展规划

### s07：主动陪伴（Proactive Agent）
- **目标**：机器人基于记忆主动发起对话
- **与 s06 的关系**：Agent 决策从"被动响应"升级为"主动触发"

### s08：多模态系统（Voice + Vision）
- **目标**：支持语音和图像输入
- **与 s06 的关系**：新增 voice_tool / vision_tool

### s09：自主规划（Planner Agent）
- **目标**：多步任务规划（Plan → Execute → Verify）
- **与 s06 的关系**：Agent 决策从"单步路由"升级为"多步规划"
