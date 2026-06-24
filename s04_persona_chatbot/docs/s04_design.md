# s04_persona_chatbot — 设计文档

## 1. 本阶段升级内容

### s03 → s04 核心变化

| 维度 | s03（Emotion Chatbot） | s04（Persona Chatbot） |
|------|----------------------|----------------------|
| **感知能力** | 用户情绪 | 用户情绪 + 机器人自身身份 |
| **核心新增模块** | — | `persona.py` |
| **回复控制** | 单层（情绪适配） | 双层（人格风格 × 情绪适配） |
| **人格切换** | 无 | 自动（情绪驱动）/ 手动 |
| **Prompt 复杂度** | `{emotion_context}` | `{persona_prompt} + {emotion_context}` |
| **用户体验** | 感知情绪，统一回复 | 感知情绪，人设化回复 |

### 升级策略：插件式人格层

```
s03:  User → EmotionDetector → ChatBot → LLMClient(emotion_prompt) → Response

s04:  User → EmotionDetector → PersonaSelector → ChatBot
           → LLMClient(persona_prompt + emotion_prompt) → Persona-aware Response
```

## 2. 架构升级

### s04 完整架构

```text
┌──────────┐     ┌──────────────────┐     ┌──────────────────┐
│   User   │────▶│ EmotionDetector  │────▶│ PersonaSelector   │
│  Input   │     │ .detect()        │     │ .select(emotion)  │
└──────────┘     └──────────────────┘     └────────┬─────────┘
                                                   │
                                          ┌────────▼─────────┐
                                          │    ChatBot        │
                                          │ 构建融合 prompt:   │
                                          │ ┌──────────────┐  │
                                          │ │ persona_prompt│  │
                                          │ │ +             │  │
                                          │ │ emotion_guide │  │
                                          │ └──────────────┘  │
                                          └────────┬─────────┘
                                                   │
                                          ┌────────▼─────────┐
                                          │   LLMClient       │
                                          │ .chat(msg, prompt)│
                                          └────────┬─────────┘
                                                   │
                                          ┌────────▼─────────┐
                                          │ Persona + Emotion │
                                          │ Aware Response    │
                                          └──────────────────┘
```

**关键设计决策：**

1. **Persona 与 Emotion 解耦**：PersonaSelector 独立于 EmotionDetector，可单独测试和扩展
2. **情绪驱动人格选择**：不同的情绪状态触发不同的人格——温柔陪伴给需要安慰的人，理性分析给愤怒的人
3. **Prompt 分层融合**：persona_prompt（我是谁）+ emotion_guide（怎么回应）两层叠加

## 3. Persona System 设计

### 3.1 Persona 类

```python
class Persona:
    name: str        # "温柔陪伴型"
    style: str       # "🌸 温柔陪伴"
    prompt: str      # 注入 system_prompt 的人格描述
    is_default: bool # 是否为默认人格
    emoji: str       # 人格表情符号
```

每个人格的核心是其 `prompt` 字段——一段自然语言描述，直接注入 LLM 的 system prompt 来控制回复风格。

### 3.2 三种预设人格

| 人格 | 设计意图 | 适用场景 |
|------|---------|---------|
| 温柔陪伴型 | 提供情感支持和共情 | 用户难过、焦虑、孤独时 |
| 理性分析型 | 冷静分析、逻辑引导 | 用户生气、需要解决问题时 |
| 傲娇型 | 轻松互动、增加趣味 | 用户开心、兴奋时 |

### 3.3 PersonaSelector 情绪→人格映射

```
sad ──────────────────────→ 温柔陪伴型（需要安慰）
lonely ───────────────────→ 温柔陪伴型（需要陪伴）
anxious ──────────────────→ 温柔陪伴型（需要安抚）
angry ────────────────────→ 理性分析型（需要理性引导）
happy ────────────────────→ 傲娇型（轻松互动）
excited ──────────────────→ 傲娇型（活泼有趣）
neutral ──────────────────→ 保持当前人格不变
```

**设计逻辑：**
- 负面情绪（sad/lonely/anxious）→ 温柔安抚型人格，提供安全感
- 愤怒 → 理性引导而非继续共情（避免"火上浇油"或显得敷衍）
- 正面情绪 → 傲娇型增加趣味性，避免温柔型过于"甜腻"
- 中性 → 不打扰用户，保持当前人设

## 4. Emotion × Persona 联动机制

### 双层 Prompt 结构

```
┌─────────────────────────────────────┐
│          Persona Layer              │
│  "你当前的身份是：温柔陪伴型"        │
│  "你喜欢用温暖的话语回应..."         │
│  （定义"我是谁"）                    │
├─────────────────────────────────────┤
│          Emotion Layer              │
│  "用户当前情绪：难过 😢"             │
│  "请以温柔、安慰的语气回应..."        │
│  （定义"如何回应"）                   │
└─────────────────────────────────────┘
```

### 融合 Prompt 模板

```
你当前的身份是：{persona_name}（{persona_style}）
{persona_prompt}

【用户当前情绪】{emotion_cn}
{emotion_guide}

请严格以上述人格的风格回应用户，同时考虑用户的情绪状态。
```

**为什么要"双层"而非"单层"？**

- 单层（仅 emotion）：机器人知道用户难过，但用"什么口吻安慰"不明确
- 单层（仅 persona）：机器人有自己的风格，但无法根据情绪调整
- 双层：机器人既知道"我是温柔的人"又知道"对方正难过"→ 精准的温柔安慰

## 5. 数据流

```text
用户输入 "气死我了，今天被甲方改了第八版方案！"
        │
        ▼
EmotionDetector.detect() → emotion = "angry"
        │
        ▼
PersonaSelector.select("angry") → persona = Rational（理性分析型）
        │
        ▼
ChatBot._build_persona_emotion_prompt(rational, "angry")
        │
        ├─ persona_prompt = "你是一个理性、客观、喜欢分析问题的聊天助手..."
        ├─ emotion_cn     = "生气 😠"
        ├─ emotion_guide  = "用户正在生气，请保持冷静、理解的语气..."
        │
        ▼
        system_prompt = """
        你当前的身份是：理性分析型（🧠 理性分析）
        你是一个理性、客观、喜欢分析问题的聊天助手...
        
        【用户当前情绪】生气 😠
        用户正在生气，请保持冷静、理解的语气，先认可对方的情绪，再温和引导。
        
        请严格以上述人格的风格回应用户，同时考虑用户的情绪状态。
        """
        │
        ▼
LLMClient.chat("气死我了...", system_prompt)
        │
        ▼
Response: "[人格：🧠 理性分析型 | 情绪：生气 😠]
           我完全理解你的 frustration——被反复改方案确实让人崩溃。
           换个角度想：第八版意味着项目还在推进，你的工作有价值。
           建议先休息一下，再和甲方约个会面对齐需求，减少无效修改。"
```

## 6. 扩展规划

### s05：长期记忆系统（Memory System）

- **目标**：跨会话记忆用户偏好和历史对话
- **与 s04 的关系**：记忆用户偏好的人格，自动应用；记住历史情绪轨迹
- **技术路径**：对话摘要 + 向量存储 + RAG

### s06：Agent 系统（Tool Use）

- **目标**：从被动回复升级为主动 Agent
- **与 s04 的关系**：不同人格的 Agent 有不同的工具调用风格
- **技术路径**：ReAct / Function Calling

### s07：主动陪伴（Proactive Chatbot）

- **目标**：机器人主动发起对话
- **与 s04 的关系**：基于人格决定问候风格（傲娇型不会说"亲爱的想你了"）
- **技术路径**：情绪曲线追踪 + 定时触发

### s08：多模态情感系统

- **目标**：支持语音语调、表情符号等多模态情感输入
- **与 s04 的关系**：多模态情感 → 更精准的情绪检测 → 更合适的人格选择
