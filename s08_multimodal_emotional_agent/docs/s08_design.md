# s08_multimodal_emotional_agent — 设计文档

## 1. 本阶段升级内容

### s07 → s08 核心变化

| 维度 | s07（Proactive） | s08（Multimodal） |
|------|-----------------|-------------------|
| 输入模态 | 仅文本 | 文本 + 语音 + 图像 |
| 输出模态 | 仅文本 | 文本 + 语音（TTS） |
| 语音识别 | — | SpeechToText（mock） |
| 语音合成 | — | TextToSpeech（mock） |
| 视觉情感 | — | ImageEmotionDetector（mock） |
| 管理中枢 | — | MultimodalManager |

## 2. 架构升级

```text
s07: User Text → Emotion → Persona → Memory → Agent → LLM → Text → Proactive

s08: ┌─ Text ──────────────────────────┐
      ├─ Audio → STT → Text ───────────┤
      └─ Image → Vision Emotion ───────┘
                    ↓
          Multimodal Manager
                    ↓
     Emotion → Persona → Memory → LLM
                    ↓
          ┌─ Text Response ────────────┐
          └─ TTS → Audio Output ───────┘
                    ↓
              Proactive Engine
```

## 3. 多模态架构设计

### 3.1 Speech Layer（语音层）

| 模块 | 功能 | 引擎 | 预留接口 |
|------|------|------|---------|
| `speech_to_text.py` | 语音→文本 | mock（文件名映射） | Whisper/FunASR/SenseVoice |
| `text_to_speech.py` | 文本→语音 | mock（文件写入） | Edge-TTS/CosyVoice/GPT-SoVITS |

**Mock STT 映射：**
- `happy.wav` → "今天好开心啊，升职了！"
- `sad.wav` → "我很难过，考试没考好..."
- 支持文件名关键词匹配 + 精确匹配

**Mock TTS：**
- 人格→语音风格映射（温柔→soft_female，理性→calm_male，傲娇→lively_female）
- 输出保存到 `assets/audio/tts_output_*.txt`

### 3.2 Vision Layer（视觉层）

| 模块 | 功能 | 引擎 | 预留接口 |
|------|------|------|---------|
| `image_emotion_detector.py` | 图像→情绪 | mock（文件名匹配） | FER/DeepFace/OpenCV |

**Mock 视觉情绪检测：**
- 支持 5 种面部表情：happy/sad/angry/surprised/neutral
- 文件名精确匹配 + 关键词匹配
- 5→7 情绪映射：surprised→excited

### 3.3 MultimodalManager（管理中枢）

三个统一处理接口：
- `process_text()` — 文本→对话→TTS
- `process_audio()` — STT 转录→对话→TTS
- `process_image()` — 视觉情绪→融合上下文→对话→TTS

## 4. 数据流

```text
!audio sad.wav
    ↓
MultimodalManager.process_audio("assets/audio/sad.wav")
    ↓
SpeechToText.transcribe_file("sad.wav")
    → "[语音识别] 我很难过，考试没考好..."
    ↓
EmotionDetector.detect("我很难过...") → "sad"
PersonaSelector.select("sad") → 温柔陪伴型
Memory.retrieve_relevant_memory(...)
    ↓
LLMClient.chat(text, system_prompt)
    → "别太难过呀～一次考试不能定义你的价值..."
    ↓
TextToSpeech.synthesize(response, "温柔陪伴型")
    → assets/audio/tts_output_20260624_223000.txt
    ↓
Memory.update_memory(...)
```

## 5. 扩展规划

### s09：自主规划 Agent（Planner）
- 多步任务规划：Plan → Execute → Verify
- 长期目标追踪

### s10：数字人系统（Digital Human）
- 3D 虚拟形象 + 实时语音
- 全双工对话

### s11：具身智能（Embodied AI）
- 机器人硬件集成
- 物理世界交互
