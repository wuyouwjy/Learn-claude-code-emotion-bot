# s06_agent_chatbot — Agent 工具调用聊天机器人

04EmotionBot 项目第六阶段：引入 **Agent 系统 + 工具调用（Tool Use）**。

## 🆕 相比 s05 的升级

| 特性 | s05 | s06 |
|------|-----|-----|
| 情感/人格/记忆 | ✅ | ✅ |
| Agent 决策 | ❌ | ✅ 规则路由 |
| 工具调用 | ❌ | ✅ 3 种内置工具 |
| 计算能力 | ❌ | ✅ AST 安全计算 |
| 搜索能力 | ❌ | ✅ 内置知识库 |
| 记忆查询 | 隐式 prompt | ✅ 显式工具 |
| 流程 | 5 步 | 6 步（+Agent 决策） |

## 内置工具

| 工具 | 触发示例 | 功能 |
|------|---------|------|
| 🔢 calculator | `128*37` `帮我算 (3+5)*2` | 安全数学计算 |
| 🔍 search | `搜索Python` `什么是情感AI` | 知识搜索 |
| 🧠 memory | `你记得我吗` `我的画像` | 记忆查询 |

## 如何运行

```bash
cd s06_agent_chatbot
python app/main.py
```

### 交互示例

```text
你：帮我算 128*37
机器人：[🔧 Agent 调用: calculator]
[人格：🌸 温柔陪伴型]
128 × 37 = 4736，结果是 4736 哦～还有其他需要计算的吗？

你：搜索什么是情感AI
机器人：[🔧 Agent 调用: search]
[人格：🌸 温柔陪伴型]
情感AI（Affective Computing）是人工智能的一个分支，
研究如何让机器识别、理解、表达和响应人类情感...

你：!tools
机器人：
🔧 已注册工具：
  - calculator: 数学计算工具...
  - search: 搜索工具...
  - memory: 记忆工具...
```

## 内置命令

| 命令 | 功能 |
|------|------|
| `!tools` | 列出所有工具 |
| `!agent on/off` | Agent 调用信息开关 |
| `!memory` | 查看记忆摘要 |
| `!memory clear` | 清空记忆 |
| `!persona list` | 列出人格 |
| `!api` / `!mock` | 切换 LLM 模式 |

## 如何测试

```bash
pytest tests/ -v
```

## 项目结构

```text
s06_agent_chatbot/
├── README.md
├── app/
│   ├── main.py                     # CLI 入口
│   ├── agent_chatbot.py            # ChatBot（五层增强）
│   ├── agent_core.py               # Agent 控制器 ⭐
│   ├── agent_emotion_detector.py   # EmotionDetector
│   ├── agent_llm_client.py         # LLMClient
│   ├── agent_persona.py            # Persona + Selector
│   ├── agent_memory.py             # Memory 管理
│   └── tools/
│       ├── calculator_tool.py      # 计算工具 ⭐
│       ├── search_tool.py          # 搜索工具 ⭐
│       └── memory_tool.py          # 记忆工具 ⭐
├── tests/test_agent.py
└── docs/s06_design.md
```

## 下一阶段 → s07_proactive

- 主动陪伴系统
- Agent 主动发起对话
