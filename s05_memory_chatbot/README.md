# s05_memory_chatbot — 记忆情感聊天机器人

04EmotionBot 项目第五阶段：在 Emotion + Persona 基础上引入 **长期记忆系统**。

## 🆕 相比 s04 的升级

| 特性 | s04 | s05 |
|------|-----|-----|
| 情感感知 | ✅ | ✅ |
| 人格系统 | ✅ 3 种 | ✅ 3 种 |
| 短期记忆 | ❌ 无 | ✅ 最近 10 轮对话 |
| 长期记忆 | ❌ 无 | ✅ 用户画像 + 情绪历史 + 事件 |
| 跨会话记忆 | ❌ 每次对话独立 | ✅ JSON 持久化 |
| 个性化回复 | 情绪+人格适配 | 情绪+人格+**历史记忆**适配 |
| Prompt 层数 | 3 层 | 5 层（+ 长期记忆 + 短期记忆） |

## 记忆系统

### 短期记忆
- 最近 10 轮对话上下文
- 保持当前会话的连贯性
- 超出上限自动淘汰旧记录

### 长期记忆（JSON 持久化）
| 记忆类型 | 存储内容 | 示例 |
|---------|---------|------|
| 用户画像 | 称呼、偏好、话题 | "小明", ["编程","跑步"], ["Python"] |
| 情绪历史 | 时间、情绪、触发文本 | "2026-06-24 | happy | 升职了" |
| 重要事件 | 时间、事件描述 | "2026-06-24 | 下周面试" |

### 自动记忆提取
- 从对话中识别 `我叫XX`、`我喜欢XX`、`我在做XX` 等模式
- 自动记录每次对话的情绪状态
- 无需 LLM，零延迟

## 如何运行

```bash
cd s05_memory_chatbot
python app/main.py
```

### 交互示例

```text
你：我叫小明，我喜欢编程
机器人：[人格：🌸 温柔陪伴型 | 情绪：平静 😐]
小明你好呀！原来你喜欢编程，那我们一定有很多共同语言～

你：你还记得我吗
机器人：[人格：🌸 温柔陪伴型]
当然记得！你叫小明，喜欢编程～我可不是那种健忘的机器人哦！

你：!memory
机器人：
📚 记忆摘要：
称呼：小明
偏好：编程
情绪记录：2 条
重要事件：0 条
短期对话：4 轮
```

### 内置命令

| 命令 | 功能 |
|------|------|
| `!memory` | 查看记忆摘要 |
| `!memory clear` | 清空所有记忆 |
| `!persona list` | 列出所有人格 |
| `!persona 温柔陪伴型` | 手动指定人格 |
| `!persona auto` | 恢复自动人格 |
| `!api` / `!mock` | 切换 LLM 模式 |

## 如何测试

```bash
cd s05_memory_chatbot
pytest tests/ -v
```

## 项目结构

```text
s05_memory_chatbot/
├── README.md
├── app/
│   ├── main.py                     # CLI 入口（含 !memory 命令）
│   ├── memory_chatbot.py           # ChatBot（四层增强）
│   ├── memory.py                   # Memory 管理器
│   ├── memory_emotion_detector.py  # EmotionDetector
│   ├── memory_llm_client.py        # LLMClient
│   └── memory_persona.py           # Persona + Selector
├── storage/
│   └── memory_store.json           # 记忆持久化文件
├── tests/
│   └── test_memory.py              # 28 项 pytest 测试
└── docs/
    └── s05_design.md
```

## 下一阶段目标 → s06_agent

- 工具调用能力（Tool Use）
- 从被动回复升级为主动 Agent
