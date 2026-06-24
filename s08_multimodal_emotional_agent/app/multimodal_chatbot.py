"""
s08_multimodal_emotional_agent — ChatBot 类（多模态增强版）

新增能力：
  - chat_text()  : 文本对话
  - chat_audio() : 语音对话（STT → 对话 → TTS）
  - chat_image() : 图像情绪检测 + 对话
"""

from pathlib import Path
from typing import Any, Optional

from multimodal_emotion_detector import EmotionDetector
from multimodal_llm_client import LLMClient
from multimodal_memory import Memory
from multimodal_manager import MultimodalManager
from multimodal_persona import Persona, PersonaSelector
from multimodal_proactive_engine import ProactiveEngine


class ChatBot:
    """多模态情感聊天机器人。

    支持文本/语音/图像输入，文本/语音输出。
    集成 Emotion + Persona + Memory + Agent + Proactive + Multimodal 七层。

    Attributes:
        multimodal: 多模态管理器（STT/TTS/图像情绪检测）。
    """

    SELF_INTRO: str = (
        "我是 04EmotionBot，一个多模态情感聊天机器人！\n"
        "目前我处于 s08 阶段：支持文本、语音、图像三种输入模态，\n"
        "以及文本和语音两种输出模态。"
    )

    def __init__(
        self,
        llm_mode: str = "mock",
        emotion_mode: str = "rule",
        auto_persona: bool = True,
        proactive_mode: bool = True,
        stt_engine: str = "mock",
        tts_engine: str = "mock",
        vision_engine: str = "mock",
        storage_path: str = "",
    ) -> None:
        self.llm = LLMClient(mode=llm_mode)
        self.emotion_detector = EmotionDetector(mode=emotion_mode)
        self.persona_selector = PersonaSelector(auto_select=auto_persona)
        self.memory = Memory(storage_path=storage_path or None)

        # 多模态管理器
        self.multimodal = MultimodalManager(
            stt_engine=stt_engine, tts_engine=tts_engine, vision_engine=vision_engine
        )

        # 显示控制
        self.show_emotion: bool = True
        self.show_persona: bool = True

        # 主动陪伴引擎
        self.proactive_engine = ProactiveEngine(
            memory=self.memory, emotion_detector=self.emotion_detector,
            persona_selector=self.persona_selector, llm=self.llm,
        )
        self.proactive_mode = proactive_mode

        if llm_mode == "api": self.llm.enable_api()
        if emotion_mode == "llm": self.emotion_detector.llm_client = self.llm

    # ── 统一接口 ──────────────────────────────────────────────

    def chat_text(self, text: str) -> dict[str, Any]:
        """处理文本输入并返回完整结果。

        Args:
            text: 用户文本。

        Returns:
            dict: {text_response, audio_path, modality, emotion, persona_name, tts_spoken}
        """
        result = self.multimodal.process_text(
            text=text,
            emotion_detector=self.emotion_detector,
            persona_selector=self.persona_selector,
            memory=self.memory,
            llm=self.llm,
            persona_name=self.current_persona.name,
        )

        # Proactive 检查
        if self.proactive_mode and self.proactive_engine.should_proactive_talk():
            proactive_msg = self.proactive_engine.generate_proactive_message()
            result["text_response"] += f"\n\n💬 {proactive_msg}"

        return result

    def chat_audio(self, audio_path: str) -> dict[str, Any]:
        """处理语音输入。

        Args:
            audio_path: 音频文件路径。

        Returns:
            dict: {text_response, audio_path, modality, transcribed_text, ...}
        """
        return self.multimodal.process_audio(
            audio_path=audio_path,
            emotion_detector=self.emotion_detector,
            persona_selector=self.persona_selector,
            memory=self.memory,
            llm=self.llm,
        )

    def chat_image(self, image_path: str, caption: str = "") -> dict[str, Any]:
        """处理图像输入。

        Args:
            image_path: 图像文件路径。
            caption: 用户对图片的描述（可选）。

        Returns:
            dict: {text_response, visual_emotion, modality, ...}
        """
        return self.multimodal.process_image(
            image_path=image_path,
            emotion_detector=self.emotion_detector,
            persona_selector=self.persona_selector,
            memory=self.memory,
            llm=self.llm,
            caption=caption,
        )

    def reply(self, text: str) -> str:
        """文本快捷回复（兼容旧接口）。"""
        result = self.chat_text(text)
        return result["text_response"]

    def speak(self, text: str) -> None:
        """朗读文本。"""
        self.multimodal.speak(text, self.current_persona.name)

    # ── 控制方法 ──────────────────────────────────────────────

    def switch_to_api(self): return self.llm.enable_api()
    def set_persona(self, n): return self.persona_selector.set_persona(n)
    def set_auto_persona(self): self.persona_selector.set_auto()
    def list_personas(self): return self.persona_selector.list_personas()
    def clear_memory(self): self.memory.clear()
    def get_memory_summary(self): return self.memory.summary()
    def get_stats(self): return self.multimodal.stats

    @property
    def current_persona(self): return self.persona_selector.current_persona
    @property
    def current_llm_mode(self): return self.llm.mode
