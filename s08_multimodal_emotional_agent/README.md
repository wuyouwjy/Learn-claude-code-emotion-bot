# s08_multimodal_emotional_agent — 多模态情感聊天机器人

04EmotionBot 项目第八阶段：支持 **文本 + 语音 + 图像** 三种输入模态。

## 🆕 相比 s07 的升级

| 特性 | s07 | s08 |
|------|-----|-----|
| 情感/人格/记忆/主动 | ✅ | ✅ |
| 文本输入 | ✅ | ✅ |
| 语音输入（STT） | ❌ | ✅ mock |
| 语音输出（TTS） | ❌ | ✅ mock |
| 图像情绪检测 | ❌ | ✅ mock |
| 多模态管理 | — | MultimodalManager |

## 三种输入模态

| 模态 | 命令 | 处理流程 |
|------|------|---------|
| 📝 文本 | 直接输入 | 文本→Emotion→LLM→回复→TTS |
| 🎤 语音 | `!audio sad.wav` | 音频→STT→文本→LLM→回复→TTS |
| 🖼️ 图像 | `!image happy_face.jpg` | 图像→视觉情绪→LLM→回复→TTS |

## 如何运行

```bash
cd s08_multimodal_emotional_agent
python app/main.py
```

### 交互示例

```text
你：你好
机器人：[LLM 模拟] 你好呀！

你：!audio sad.wav
🎤 处理语音文件: sad.wav
机器人：[转录] [语音识别] 我很难过，考试没考好...
机器人：[LLM 模拟] 别太难过呀～失败是成功之母...

你：!image happy_face.jpg
🖼️ 分析图像: happy_face.jpg
机器人：[视觉情绪: happy (置信度 92%)]
看到你笑得这么开心，我也被感染了呢！

你：!stats
机器人：📊 模态统计：文本=1 语音=1 图像=1 TTS=3
```

## 内置命令

| 命令 | 功能 |
|------|------|
| `!audio <文件名>` | 语音文件对话 |
| `!image <文件名>` | 图像情绪检测 |
| `!speak <文本>` | TTS 模拟朗读 |
| `!stats` | 查看模态统计 |
| `!persona list` | 列出人格 |

## 项目结构

```text
s08_multimodal_emotional_agent/
├── README.md
├── app/
│   ├── main.py                       # CLI（多模态命令）
│   ├── multimodal_chatbot.py         # ChatBot（多模态版）
│   ├── multimodal_manager.py         # 多模态管理器 ⭐
│   ├── multimodal_emotion_detector.py
│   ├── multimodal_llm_client.py
│   ├── multimodal_persona.py
│   ├── multimodal_memory.py
│   ├── multimodal_proactive_engine.py
│   ├── speech/
│   │   ├── speech_to_text.py         # STT（mock）⭐
│   │   └── text_to_speech.py         # TTS（mock）⭐
│   └── vision/
│       └── image_emotion_detector.py # 图像情绪检测 ⭐
├── assets/audio/  assets/images/
├── tests/test_multimodal.py
└── docs/s08_design.md
```

## 扩展接口

所有 mock 模块均预留真实引擎接口：
- STT → Whisper / FunASR
- TTS → Edge-TTS / CosyVoice
- Vision → FER / DeepFace

## 下一阶段 → s09_planner

- 自主规划 Agent
- 多步任务分解与执行
