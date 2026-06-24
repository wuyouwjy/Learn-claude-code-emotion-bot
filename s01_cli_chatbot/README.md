# s01_cli_chatbot — 命令行聊天机器人

04EmotionBot 项目的第一阶段：基于规则的 CLI 聊天机器人。

## 当前功能

- ✅ 支持关键词匹配：`你好`、`你是谁`、`谢谢`、`再见`
- ✅ 英文关键词同步支持：`hello`、`hi`、`bye`、`thank you`、`who are you`
- ✅ 未知输入返回友好的默认提示
- ✅ `exit` / `quit` 命令退出
- ✅ `Ctrl+C` / `Ctrl+D` 优雅退出
- ✅ 完整的 pytest 单元测试

## 当前限制

- ❌ 不使用任何大模型，无法进行自由对话
- ❌ 不支持情感识别
- ❌ 不支持记忆系统（每次对话独立，无上下文）
- ❌ 不支持多轮对话状态追踪
- ❌ 仅识别关键词，不理解语义

## 如何运行

```bash
# 1. 安装依赖（在项目根目录）
pip install -r requirements.txt

# 2. 运行程序（在 s01_cli_chatbot 目录下）
cd s01_cli_chatbot
python app/main.py
```

## 如何测试

```bash
# 在 s01_cli_chatbot 目录下运行
pytest tests/ -v
```

预期输出：

```text
tests/test_chatbot.py::TestChatBotGreeting::test_greeting_chinese PASSED
tests/test_chatbot.py::TestChatBotGreeting::test_greeting_english_hello PASSED
tests/test_chatbot.py::TestChatBotGreeting::test_greeting_english_hi PASSED
tests/test_chatbot.py::TestChatBotGreeting::test_greeting_with_extra_spaces PASSED
tests/test_chatbot.py::TestChatBotIntro::test_intro_chinese PASSED
tests/test_chatbot.py::TestChatBotIntro::test_intro_chinese_with_question_mark PASSED
tests/test_chatbot.py::TestChatBotIntro::test_intro_english PASSED
tests/test_chatbot.py::TestChatBotFarewell::test_farewell_chinese PASSED
tests/test_chatbot.py::TestChatBotFarewell::test_farewell_baibai PASSED
tests/test_chatbot.py::TestChatBotFarewell::test_farewell_english_bye PASSED
tests/test_chatbot.py::TestChatBotThanks::test_thanks_chinese PASSED
tests/test_chatbot.py::TestChatBotThanks::test_thanks_english PASSED
tests/test_chatbot.py::TestChatBotDefault::test_unknown_input PASSED
tests/test_chatbot.py::TestChatBotDefault::test_empty_input PASSED
tests/test_chatbot.py::TestChatBotDefault::test_random_english PASSED
tests/test_chatbot.py::TestChatBotReplyType::test_reply_returns_string PASSED
tests/test_chatbot.py::TestChatBotReplyType::test_reply_never_empty PASSED
```

## 项目结构

```text
s01_cli_chatbot/
├── README.md            # 本文件
├── app/
│   ├── main.py          # 命令行入口 & 交互循环
│   └── chatbot.py       # ChatBot 类 & 规则匹配逻辑
├── tests/
│   └── test_chatbot.py  # pytest 单元测试
└── docs/
    └── s01_design.md    # 设计文档
```

## 下一阶段目标 → s02_llm_chatbot

- 接入 Claude API（或其他大模型）
- 替换 if-elif 规则为 LLM 调用
- 实现真正的自由对话能力
- 处理 API Key 安全管理和异常处理
