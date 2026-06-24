# s07_proactive_chatbot — 主动陪伴聊天机器人

04EmotionBot 项目第七阶段：从"被动响应"升级为 **主动陪伴型 AI**。

## 🆕 相比 s06 的升级

| 特性 | s06 | s07 |
|------|-----|-----|
| 情感/人格/记忆/Agent | ✅ | ✅ |
| 主动关怀 | ❌ | ✅ 3 种触发机制 |
| 情绪趋势分析 | ❌ | ✅ 趋势追踪 |
| 主动 vs 被动 | 纯被动 | 被动 + 主动双模式 |
| 冷却控制 | — | ✅ 防打扰 |

## 主动能力

| 触发条件 | 触发场景 | 行为 |
|---------|---------|------|
| 🔴 连续负面 | 3 轮以上 sad/angry/anxious | 主动安慰 |
| 🟡 压力感知 | 记忆含"面试""加班"等 | 主动关心 |
| 🟢 时间问候 | 首次对话 / 离线 >30min | 主动问候 |

## 如何运行

```bash
cd s07_proactive_chatbot
python app/main.py
```

### 交互示例

```text
你：最近压力好大，快崩溃了
机器人：[情绪：焦虑 😰]
我能感受到你的压力...这种时候更要照顾好自己呀。

你：每天都在加班
机器人：[情绪：难过 😢]
加班确实很消耗人，记得给自己留点喘息的时间。

你：算了不说了
机器人：好的～
💬 [主动关怀 · consecutive_negative]
我注意到你最近似乎一直很消沉...不管发生什么，
我都在这里陪着你，想说的时候随时找我。
```

### 内置命令

| 命令 | 功能 |
|------|------|
| `!trend` | 查看情绪趋势分析 |
| `!proactive on/off` | 主动陪伴开关 |
| `!tools` | 列出所有 Agent 工具 |
| `!persona list` | 列出所有人格 |
| `!memory` | 查看记忆摘要 |

## 项目结构

```text
s07_proactive_chatbot/
├── README.md
├── app/
│   ├── main.py                       # CLI 入口
│   ├── proactive_chatbot.py          # ChatBot（六层增强）
│   ├── proactive_engine.py           # 主动陪伴引擎 ⭐
│   ├── proactive_agent.py            # Agent 控制器
│   ├── proactive_emotion_detector.py
│   ├── proactive_llm_client.py
│   ├── proactive_persona.py
│   ├── proactive_memory.py
│   └── tools/                        # calculator/search/memory
├── tests/test_proactive.py
└── docs/s07_design.md
```

## 下一阶段 → s08_multimodal

- 多模态情感识别（语音 + 视觉）
