# s02_llm_chatbot — LLM 智能聊天机器人

04EmotionBot 项目第二阶段：从规则匹配升级为 **大模型驱动** 的智能聊天机器人。

## 🆕 相比 s01 的升级

| 特性 | s01 | s02 |
|------|-----|-----|
| 回复引擎 | if-elif 规则 | LLM 大模型 |
| 对话范围 | 仅 5 个关键词 | 自由对话 |
| 运行模式 | 单模式 | mock / api 双模式 |
| 模型支持 | 无 | DeepSeek v4-pro（可扩展） |

## 当前功能

- ✅ **Mock 模式**（默认）：无网络、无 API Key 也能运行
- ✅ **API 模式**：接入 DeepSeek v4-pro 大模型，真正自由对话
- ✅ 运行时动态切换模式（`!api` / `!mock` 命令）
- ✅ 命令行参数选择初始模式（`--api` / `--mock`）
- ✅ 完整的 pytest 单元测试（mock 模式下运行）
- ✅ 接口与 s01 向后兼容

## 如何运行

### Mock 模式（默认，无需配置）

```bash
cd s02_llm_chatbot
python app/main.py
```

### API 模式（需要配置环境变量）

```bash
# 1. 设置环境变量（DeepSeek API Key）
# Windows PowerShell:
$env:ANTHROPIC_AUTH_TOKEN="sk-your-deepseek-api-key"
$env:ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic"
$env:ANTHROPIC_MODEL="deepseek-v4-pro"

# Windows CMD:
set ANTHROPIC_AUTH_TOKEN=sk-your-deepseek-api-key
set ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
set ANTHROPIC_MODEL=deepseek-v4-pro

# Linux / macOS:
export ANTHROPIC_AUTH_TOKEN="sk-your-deepseek-api-key"
export ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic"
export ANTHROPIC_MODEL="deepseek-v4-pro"

# 2. 安装依赖
pip install anthropic

# 3. 以 API 模式启动
python app/main.py --api

# 或者在 mock 模式启动后，输入 !api 动态切换
```

### 交互示例

```text
==================================================
  04EmotionBot — s02 LLM 聊天机器人
==================================================
  运行模式：📦 Mock 模式（模拟 LLM）
  命令说明：
    - 直接输入文字与机器人自由对话
    - 输入 'exit' 或 'quit' 退出程序
    - 输入 '!api' 尝试切换到 API 模式
    - 输入 '!mock' 切换回 Mock 模式
==================================================

你：你好
机器人：[LLM 模拟回复] 我收到了你的消息：「你好」
（当前为 mock 模式，请使用 --api 参数切换到真实大模型）

你：!api
机器人：已切换到 API 模式！模型: deepseek-v4-pro

你：你好
机器人：你好呀！很高兴见到你，今天有什么想聊的吗？

你：exit
机器人：再见！有什么想聊的随时回来找我哦~
```

## 如何测试

```bash
cd s02_llm_chatbot
pytest tests/ -v
```

测试全部在 mock 模式下运行，无需 API Key：

```text
tests/test_llm_chatbot.py::TestLLMClientMock::test_chat_returns_string PASSED
tests/test_llm_chatbot.py::TestLLMClientMock::test_chat_not_empty PASSED
tests/test_llm_chatbot.py::TestLLMClientMock::test_chat_contains_mock_hint PASSED
tests/test_llm_chatbot.py::TestLLMClientMock::test_chat_echoes_input PASSED
tests/test_llm_chatbot.py::TestLLMClientMock::test_default_mode_is_mock PASSED
tests/test_llm_chatbot.py::TestLLMClientMock::test_enable_api_without_key PASSED
tests/test_llm_chatbot.py::TestChatBotMock::test_reply_returns_string PASSED
tests/test_llm_chatbot.py::TestChatBotMock::test_reply_not_empty PASSED
tests/test_llm_chatbot.py::TestChatBotMock::test_reply_handles_chinese PASSED
tests/test_llm_chatbot.py::TestChatBotMock::test_reply_handles_english PASSED
tests/test_llm_chatbot.py::TestChatBotMock::test_reply_empty_input PASSED
tests/test_llm_chatbot.py::TestChatBotMock::test_reply_whitespace_only PASSED
tests/test_llm_chatbot.py::TestChatBotMock::test_current_mode_property PASSED
tests/test_llm_chatbot.py::TestChatBotMock::test_default_mode_is_mock PASSED
tests/test_llm_chatbot.py::TestChatBotInterface::test_reply_signature_matches_s01 PASSED
tests/test_llm_chatbot.py::TestChatBotInterface::test_self_intro_exists PASSED
tests/test_llm_chatbot.py::TestChatBotInterface::test_switch_to_api_method_exists PASSED
```

## 项目结构

```text
s02_llm_chatbot/
├── README.md             # 本文件
├── app/
│   ├── main.py           # 命令行入口 & 交互循环
│   ├── llm_chatbot.py    # ChatBot 类（委托 LLMClient）
│   └── llm_client.py     # LLM 客户端（mock + DeepSeek API）
├── tests/
│   └── test_llm_chatbot.py   # 17 项 pytest 测试
└── docs/
    └── s02_design.md     # 设计文档
```

## 当前限制

- ❌ 不支持情感识别（s03 规划中）
- ❌ 不支持人格切换（s04 规划中）
- ❌ 不支持长期记忆（s05 规划中）
- ❌ 不支持工具调用 / Agent（s06 规划中）
- ⚠️ API 模式需要 `anthropic` SDK 和有效的 DeepSeek API Key

## 下一阶段目标 → s03_emotion

- 引入情感识别模块
- 让机器人感知用户情绪状态
- 根据情绪调整回复风格
