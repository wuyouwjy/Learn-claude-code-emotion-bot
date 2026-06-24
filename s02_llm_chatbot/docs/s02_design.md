# s02_llm_chatbot — 设计文档

## 1. 本阶段升级内容

### s01 → s02 核心变化

| 维度 | s01（CLI Chatbot） | s02（LLM Chatbot） |
|------|-------------------|-------------------|
| **回复机制** | if-elif 规则匹配 | LLM 生成式回复 |
| **对话能力** | 仅识别 5 个关键词 | 自由对话，理解语义 |
| **核心模块** | `chatbot.py`（规则引擎） | `llm_chatbot.py` + `llm_client.py`（LLM 客户端） |
| **外部依赖** | 无 | `anthropic` SDK（可选） |
| **运行模式** | 单一模式 | mock / api 双模式 |
| **扩展性** | 修改规则需改代码 | 调整 system prompt 即可 |

### 升级策略：可插拔式

```
s01:  User → ChatBot.reply() → if-elif 规则 → Response

s02:  User → ChatBot.reply() → LLMClient.chat() → [mock | DeepSeek v4-pro] → Response
```

- **对外接口不变**：`ChatBot.reply(text: str) -> str` 签名与 s01 完全一致
- **内部逻辑替换**：规则引擎 → LLM 客户端
- **s01 不受影响**：s01 代码零修改，两个版本可同时运行

## 2. 架构变化

### s01 架构

```text
┌──────────┐     ┌─────────────┐     ┌──────────┐
│   User   │────▶│  Rule Engine│────▶│ Response │
│  Input   │     │ (if-elif)   │     │  (固定)   │
└──────────┘     └─────────────┘     └──────────┘
```

### s02 架构

```text
┌──────────┐     ┌──────────┐     ┌────────────┐     ┌──────────┐
│   User   │────▶│  ChatBot │────▶│  LLMClient │────▶│ Response │
│  Input   │     │ .reply() │     │  .chat()   │     │  (生成式)  │
└──────────┘     └──────────┘     └─────┬──────┘     └──────────┘
                                        │
                            ┌───────────┴───────────┐
                            │                       │
                        ┌───────┐            ┌──────┐
                        │ Mock  │            │ API  │
                        │ Mode  │            │ Mode │
                        └───────┘            └──┬───┘
                                                │
                                          ┌─────┴─────┐
                                          │ DeepSeek  │
                                          │ v4-pro    │
                                          └───────────┘
```

**关键设计决策：**

1. **双模式运行**：mock 模式保证项目始终可运行（无需网络/API Key），api 模式提供真正的 LLM 体验
2. **LLMClient 独立封装**：将 API 调用细节与聊天逻辑分离，便于后续替换底层模型提供商
3. **接口向后兼容**：`reply()` 方法签名不变，上层调用方（如未来的 Web UI）无需修改

## 3. 模块说明

### 3.1 `app/main.py`

| 项目 | 说明 |
|------|------|
| **职责** | 命令行交互循环 + 模式切换 |
| **启动参数** | `--mock`（默认）/ `--api` |
| **内置命令** | `!api` 切换到 API 模式，`!mock` 切回 Mock |
| **退出方式** | `exit` / `quit` 或 `Ctrl+C` / `Ctrl+D` |

### 3.2 `app/llm_chatbot.py`

| 项目 | 说明 |
|------|------|
| **类名** | `ChatBot` |
| **核心方法** | `reply(text: str) -> str`（与 s01 签名一致） |
| **新增方法** | `switch_to_api() -> bool` |
| **新增属性** | `current_mode -> str` |
| **内部变化** | 从 if-elif 规则替换为委托 `LLMClient.chat()` |

### 3.3 `app/llm_client.py`

| 项目 | 说明 |
|------|------|
| **类名** | `LLMClient` |
| **核心方法** | `chat(message: str) -> str` |
| **运行模式** | `mock`（模拟 LLM）/ `api`（DeepSeek 真实调用） |
| **API 协议** | Anthropic Messages API（兼容 DeepSeek） |
| **环境变量** | `ANTHROPIC_AUTH_TOKEN`、`ANTHROPIC_BASE_URL`、`ANTHROPIC_MODEL` |

**LLMClient 模式切换逻辑：**

```python
def enable_api(self) -> bool:
    1. 检查 ANTHROPIC_AUTH_TOKEN 是否存在
    2. 尝试导入 anthropic SDK
    3. 创建 Anthropic 客户端实例（base_url 指向 DeepSeek）
    4. 成功 → mode="api"，返回 True
    5. 失败 → 保持 mode="mock"，返回 False
```

## 4. 数据流

```text
用户输入 "你好，今天天气真好"
        │
        ▼
main.py: input("你：")
        │
        ├─ "exit" / "quit" → 退出
        ├─ "!api"         → 切换 API 模式
        ├─ "!mock"        → 切换 Mock 模式
        ├─ 空输入          → 跳过
        │
        ▼
bot.reply(user_input)
        │
        ▼
llm_client.chat(message)
        │
        ├─ mock 模式 → f"[LLM 模拟回复] {message}"
        │
        └─ api  模式 → anthropic.Anthropic(
                            base_url="https://api.deepseek.com/anthropic",
                            api_key=os.getenv("ANTHROPIC_AUTH_TOKEN"),
                        ).messages.create(
                            model="deepseek-v4-pro",
                            system="你是一个名叫 04EmotionBot 的情感聊天机器人...",
                            messages=[{"role": "user", "content": message}],
                        )
        │
        ▼
print(f"机器人：{response}")
```

## 5. 扩展规划

s02 作为"接入大模型"的关键节点，为后续阶段奠定了生成式回复的基础。

### s03：情感识别（Emotion Detection）

- **目标**：在 LLM 回复的基础上，识别用户输入的情感倾向
- **技术路径**：利用 LLM 本身的情感分析能力（system prompt 注入情感分析指令），或引入独立的轻量级文本分类模型
- **依赖 s02**：LLMClient 是情感识别 Prompt 的载体

### s04：人格系统（Persona System）

- **目标**：为机器人赋予可配置的人格特征
- **技术路径**：在 LLMClient 的 system prompt 中注入人格描述（温柔、幽默、理性等）
- **依赖 s02**：LLMClient 的 system prompt 机制是人格系统的实现基础

### s05：长期记忆（Memory System）

- **目标**：跨会话记忆用户偏好和历史对话
- **技术路径**：对话摘要 → 向量存储 → 检索增强生成（RAG）
- **依赖 s02**：LLMClient 的消息历史管理是记忆注入的入口

### s06：Agent 系统（Tool Use）

- **目标**：从被动回复升级为主动 Agent，可执行外部工具
- **技术路径**：ReAct / Function Calling 模式，集成工具调用能力
- **依赖 s02**：LLMClient 的 API 调用是 Agent 推理的核心引擎
