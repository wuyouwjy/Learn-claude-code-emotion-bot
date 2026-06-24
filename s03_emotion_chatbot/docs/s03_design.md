# s03_emotion_chatbot — 设计文档

## 1. 本阶段升级内容

### s02 → s03 核心变化

| 维度 | s02（LLM Chatbot） | s03（Emotion Chatbot） |
|------|-------------------|----------------------|
| **对话能力** | LLM 自由对话 | LLM 自由对话 + 情感感知 |
| **情感识别** | 无 | 7 种情感分类（happy/sad/angry/anxious/excited/lonely/neutral） |
| **回复策略** | 固定 system prompt | 动态注入情感上下文的 system prompt |
| **核心新增模块** | — | `emotion_detector.py` |
| **LLMClient 升级** | 硬编码 system prompt | `chat()` 支持动态 `system_prompt` 参数 |
| **ChatBot 升级** | 直接调用 LLM | 先检测情感 → 构建 prompt → 调用 LLM |

### 升级策略：插件式情感层

```
s02:  User → ChatBot → LLMClient.chat() → Response

s03:  User → EmotionDetector.detect() → ChatBot → LLMClient.chat(emotion_prompt) → Emotion-aware Response
```

- **s01/s02 零修改**：旧代码完全不受影响
- **LLMClient 向后兼容**：`chat(message)` 不传 `system_prompt` 时行为与 s02 一致
- **EmotionDetector 独立可用**：可单独用于任何文本的情感分类

## 2. 架构升级

### s02 架构

```text
┌──────────┐     ┌──────────┐     ┌────────────┐     ┌──────────┐
│   User   │────▶│  ChatBot │────▶│  LLMClient │────▶│ Response │
│  Input   │     │ .reply() │     │  .chat()   │     │          │
└──────────┘     └──────────┘     └────────────┘     └──────────┘
```

### s03 架构

```text
┌──────────┐     ┌──────────────────┐     ┌──────────┐     ┌────────────┐     ┌──────────────────────┐
│   User   │────▶│ EmotionDetector  │────▶│  ChatBot │────▶│  LLMClient │────▶│ Emotion-aware        │
│  Input   │     │ .detect()        │     │ .reply() │     │  .chat()   │     │ Response             │
└──────────┘     └──────────────────┘     └──────────┘     └────────────┘     └──────────────────────┘
                        │                                             │
                        │  emotion = "happy"                          │  system_prompt += emotion context
                        │                                             │
                 ┌──────┴──────┐                              ┌───────┴───────┐
                 │ rule-based  │                              │ "用户当前情绪： │
                 │ keyword     │                              │  开心 😊      │
                 │ matching    │                              │  请以欢快的    │
                 └─────────────┘                              │  语气回应..."  │
                                                              └───────────────┘
```

**关键设计决策：**

1. **情感检测与回复生成分离**：`EmotionDetector` 独立于 `ChatBot`，可单独测试和替换
2. **双模式检测**：规则模式（默认，零延迟）和 LLM 模式（更准确，需网络）
3. **提示词工程**：通过 `emotion_reply_guide()` 将情感标签映射为具体的回复风格指导

## 3. 情感计算模块设计

### 3.1 EmotionDetector — 规则模式（默认）

```
输入文本 → 关键词词典匹配 → 计算各情感得分 → 返回最高分情感
```

**关键词词典设计：**
- 7 种情感各维护一组关键词（中文 + 英文）
- 匹配逻辑：`if keyword in text_lower`，关键词越长权重越高（`score += len(keyword)`）
- 多情感共存时，取累计得分最高者
- 所有情感得分为 0 → 返回 `neutral`

**规则模式优势：**
- 零延迟，无需网络
- 确定性输出，可预测
- 覆盖常见中文情感表达

**规则模式局限：**
- 无法理解上下文（反讽、隐含情感）
- 关键词覆盖有限
- 无法识别混合情感的细微差别

### 3.2 EmotionDetector — LLM 模式（扩展）

```
输入文本 → LLM 分类 prompt → 解析返回的情感标签
```

**分类 prompt 模板：**
```
你是一个情感分析专家。请分析以下用户消息的情感，
从以下 7 个标签中选择最合适的一个返回：
happy, sad, angry, anxious, neutral, excited, lonely

用户消息：{text}
情感标签：
```

**LLM 模式优势：**
- 能理解语义和上下文
- 可识别反讽、隐喻等复杂表达
- 对未见过的表达方式也有泛化能力

**LLM 模式局限：**
- 需要 API 调用，有网络延迟和成本
- 结果不保证 100% 确定
- 依赖 LLM 模型的情感分析能力

## 4. Prompt Engineering 改进

s03 的核心创新在于将**情感上下文动态注入 system prompt**：

### s02 的 system prompt（固定）
```
你是一个名叫 04EmotionBot 的情感聊天机器人。
你友善、热情，喜欢用中文与人交流。
回答简洁明了，控制在 3-5 句话以内。
```

### s03 的 system prompt（动态情感注入）
```
你是一个名叫 04EmotionBot 的情感聊天机器人。
你友善、热情，喜欢用中文与人交流。
回答简洁明了，控制在 3-5 句话以内。

【重要】用户当前的情绪状态是：{emotion_cn}
{emotion_guide}

请根据用户的情绪状态，调整你的回复语气和内容，让用户感到被理解和关心。
```

**7 种情感的回复风格指导：**

| 情感 | 指导策略 |
|------|---------|
| happy | 欢快、积极的语气，适当分享喜悦 |
| sad | 温柔、安慰的语气，表达共情和支持 |
| angry | 冷静、理解的语气，先认可情绪，再温和引导 |
| anxious | 安抚、镇定的语气，提供安全感 |
| neutral | 自然、友好的语气，正常交流 |
| excited | 热情、有活力的语气，一起分享激动 |
| lonely | 温暖、陪伴的语气，让用户感到被关心 |

## 5. 数据流

```text
用户输入 "今天好开心啊，升职了！"
        │
        ▼
EmotionDetector.detect("今天好开心啊，升职了！")
        │
        ├─ 关键词匹配: "开心" → score=2
        ├─ 关键词匹配: "太" → 不在词典中
        ├─ 最高分: happy (score=2)
        ▼
        emotion = "happy"
        │
        ▼
ChatBot._build_emotion_prompt("happy")
        │
        ├─ emotion_cn = "开心 😊"
        ├─ emotion_guide = "用户心情很好，请以同样欢快、积极的语气回应..."
        ▼
        system_prompt = "...用户当前的情绪状态是：开心 😊
                         用户心情很好，请以同样欢快、积极的语气回应..."
        │
        ▼
LLMClient.chat("今天好开心啊，升职了！", system_prompt=system_prompt)
        │
        ▼
Response: "[感知情绪：开心 😊]
           恭喜恭喜！升职可是大喜事啊！你的努力终于得到了回报，
           一定要好好庆祝一下！"
```

## 6. 扩展规划

### s04：人格系统（Persona System）

- **目标**：为机器人赋予可配置的人格特征
- **与 s03 的关系**：persona 影响 system prompt 的基础语气，与 emotion 指导叠加
- **技术路径**：`system_prompt = persona_base + emotion_context`

### s05：长期记忆（Memory System）

- **目标**：跨会话记忆用户偏好和历史对话
- **与 s03 的关系**：记忆中的历史情感轨迹可用于更精准的情绪预测
- **技术路径**：对话摘要 → 向量存储 → RAG 增强

### s06：Agent 系统（Tool Use）

- **目标**：从被动回复升级为主动 Agent
- **与 s03 的关系**：情感感知使 Agent 的工具调用更人性化
- **技术路径**：ReAct / Function Calling + 情感上下文

### s07：主动陪伴（Proactive Chatbot）

- **目标**：机器人主动发起对话，提供情感陪伴
- **与 s03 的关系**：基于情绪状态决定是否主动问候
- **技术路径**：情绪曲线追踪 + 定时触发 + 主动消息生成
