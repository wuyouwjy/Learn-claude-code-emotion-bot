"""
s08_multimodal_emotional_agent — Multimodal Manager 模块

多模态管理器：统一调度文本/语音/图像三种输入模态，
路由到对应处理模块，并协调 Emotion/Persona/Memory/Agent/LLM 全链路。

模态输入类型：
  - text  : 纯文本（默认）
  - audio : 语音文件 / 流
  - image : 图像文件
"""

from pathlib import Path
from typing import Any, Optional

from multimodal_emotion_detector import EmotionDetector
from multimodal_llm_client import LLMClient
from multimodal_memory import Memory
from multimodal_persona import PersonaSelector
from speech.speech_to_text import SpeechToText
from speech.text_to_speech import TextToSpeech
from vision.image_emotion_detector import ImageEmotionDetector


class MultimodalManager:
    """多模态管理器。

    统一管理所有输入/输出模态的处理流程：
      - 语音 → STT 转录 → 文本
      - 图像 → 视觉情绪检测 → 情绪标签
      - 文本 → LLM 对话 → 文本回复 → TTS 语音

    核心流程：
      路由识别 → 模态处理 → Emotion/Persona/Memory 链 → LLM → TTS 输出

    Attributes:
        stt: 语音转文本引擎。
        tts: 文本转语音引擎。
        image_detector: 图像情绪检测器。
    """

    def __init__(
        self,
        stt_engine: str = "mock",
        tts_engine: str = "mock",
        vision_engine: str = "mock",
    ) -> None:
        """初始化多模态管理器。

        Args:
            stt_engine: 语音识别引擎类型。
            tts_engine: 语音合成引擎类型。
            vision_engine: 视觉情绪检测引擎类型。
        """
        self.stt = SpeechToText(engine=stt_engine)
        self.tts = TextToSpeech(engine=tts_engine)
        self.image_detector = ImageEmotionDetector(engine=vision_engine)

        # 统计信息
        self.stats: dict[str, int] = {
            "text_inputs": 0,
            "audio_inputs": 0,
            "image_inputs": 0,
            "tts_outputs": 0,
        }

    def process_text(
        self,
        text: str,
        emotion_detector: EmotionDetector,
        persona_selector: PersonaSelector,
        memory: Memory,
        llm: LLMClient,
        persona_name: str = "",
    ) -> dict[str, Any]:
        """处理纯文本输入。

        Args:
            text: 用户文本。
            emotion_detector: EmotionDetector 实例。
            persona_selector: PersonaSelector 实例。
            memory: Memory 实例。
            llm: LLMClient 实例。
            persona_name: 当前人格名称（用于 TTS 语音风格选择）。

        Returns:
            dict: {
                "text_response": str,
                "audio_path": str,
                "modality": "text",
                "tts_spoken": bool,
            }
        """
        self.stats["text_inputs"] += 1

        # 文本情绪检测
        emotion = emotion_detector.detect(text)
        persona = persona_selector.select(emotion, text)
        memory_ctx = memory.retrieve_relevant_memory(text)
        short_ctx = memory.get_short_term_context(limit=6)

        # 构建 prompt
        system_prompt = self._build_prompt(persona, emotion, memory_ctx, short_ctx)
        text_response = llm.chat(text, system_prompt=system_prompt)

        # 更新记忆
        memory.add_short_term("user", text)
        memory.add_short_term("assistant", text_response[:200])
        memory.update_memory(text, emotion)

        # TTS 语音输出
        audio_path = self.tts.synthesize(text_response, persona_name)
        self.stats["tts_outputs"] += 1

        return {
            "text_response": text_response,
            "audio_path": audio_path,
            "modality": "text",
            "emotion": emotion,
            "persona_name": persona.name,
            "tts_spoken": True,
        }

    def process_audio(
        self,
        audio_path: str,
        emotion_detector: EmotionDetector,
        persona_selector: PersonaSelector,
        memory: Memory,
        llm: LLMClient,
    ) -> dict[str, Any]:
        """处理语音输入：STT 转录 → 文本对话 → TTS 输出。

        Args:
            audio_path: 音频文件路径。
            emotion_detector: EmotionDetector 实例。
            persona_selector: PersonaSelector 实例。
            memory: Memory 实例。
            llm: LLMClient 实例。

        Returns:
            dict: 包含 text_response, audio_path, modality 等。
        """
        self.stats["audio_inputs"] += 1

        # 语音 → 文本
        transcribed_text = self.stt.transcribe_file(audio_path)

        # 委托给文本处理
        result = self.process_text(
            text=transcribed_text,
            emotion_detector=emotion_detector,
            persona_selector=persona_selector,
            memory=memory,
            llm=llm,
        )
        result["modality"] = "audio"
        result["transcribed_text"] = transcribed_text
        return result

    def process_image(
        self,
        image_path: str,
        emotion_detector: EmotionDetector,
        persona_selector: PersonaSelector,
        memory: Memory,
        llm: LLMClient,
        caption: str = "",
    ) -> dict[str, Any]:
        """处理图像输入：视觉情绪检测 → 融合文本上下文 → 对话。

        Args:
            image_path: 图像文件路径。
            emotion_detector: EmotionDetector 实例。
            persona_selector: PersonaSelector 实例。
            memory: Memory 实例。
            llm: LLMClient 实例。
            caption: 用户对图片的文字描述（可选）。

        Returns:
            dict: 包含 text_response, visual_emotion, modality 等。
        """
        self.stats["image_inputs"] += 1

        # 图像 → 情绪
        visual_result = self.image_detector.detect_file(image_path)
        visual_emotion = visual_result["emotion"]
        confidence = visual_result["confidence"]

        # 将视觉情绪映射到文本情绪系统
        mapped_emotion = ImageEmotionDetector.emotion_to_text_emotion(visual_emotion)

        # 构建融合上下文
        user_context = caption if caption else f"[用户分享了一张图片: {Path(image_path).name}]"
        full_text = (
            f"{user_context}\n"
            f"[视觉情绪检测: {visual_emotion} (置信度 {confidence:.0%})]"
        )

        # 用映射后的情绪驱动 Persona
        persona = persona_selector.select(mapped_emotion, full_text)
        memory_ctx = memory.retrieve_relevant_memory(full_text)
        short_ctx = memory.get_short_term_context(limit=6)

        system_prompt = self._build_prompt(persona, mapped_emotion, memory_ctx, short_ctx)
        text_response = llm.chat(full_text, system_prompt=system_prompt)

        # 更新记忆
        memory.add_short_term("user", user_context)
        memory.add_short_term("assistant", text_response[:200])
        memory.update_memory(user_context, mapped_emotion)

        # TTS 输出
        audio_path = self.tts.synthesize(text_response, persona.name)
        self.stats["tts_outputs"] += 1

        return {
            "text_response": text_response,
            "audio_path": audio_path,
            "modality": "image",
            "visual_emotion": visual_emotion,
            "mapped_emotion": mapped_emotion,
            "confidence": confidence,
            "persona_name": persona.name,
            "tts_spoken": True,
        }

    def speak(self, text: str, persona_name: str = "") -> None:
        """直接朗读文本（终端输出模拟语音）。"""
        self.tts.speak(text, persona_name)

    # ── 私有方法 ──────────────────────────────────────────────

    def _build_prompt(self, persona: Any, emotion: str, memory_ctx: str, short_ctx: str) -> str:
        """构建 LLM system prompt。"""
        from multimodal_emotion_detector import EmotionDetector
        return (
            f"你当前的身份是：{persona.name}（{persona.style}）\n"
            f"{persona.prompt}\n\n"
            f"【用户当前情绪】{EmotionDetector.emotion_cn_name(emotion)}\n"
            f"{EmotionDetector.emotion_reply_guide(emotion)}\n\n"
            f"【用户历史记忆】\n{memory_ctx}\n\n"
            f"【最近对话】\n{short_ctx}\n\n"
            f"请严格以上述人格的风格回应用户。"
        )
