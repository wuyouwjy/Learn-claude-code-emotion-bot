"""
s09_planner_agent — MultimodalManager 模块（多模态管理器的简化版）

s09 阶段保留多模态接口（与 s08 兼容），但默认以文本模式运行。
可扩展支持语音和图像输入，但核心焦点是规划能力。

接口保留：
  - process_text()  : 文本处理
  - process_audio() : 语音处理（stub）
  - process_image() : 图像处理（stub）
"""

from pathlib import Path
from typing import Any, Optional


class MultimodalManager:
    """多模态管理器（s09 简化版）。

    s09 专注于规划能力，多模态功能保留接口但简化实现。
    完整的多模态能力参见 s08。
    """

    def __init__(self) -> None:
        """初始化多模态管理器。"""
        self.stats: dict[str, int] = {
            "text_inputs": 0,
            "audio_inputs": 0,
            "image_inputs": 0,
        }

    def process_text(
        self,
        text: str,
        emotion_detector: Any,
        persona_selector: Any,
        memory: Any,
        llm: Any,
        persona_name: str = "",
    ) -> dict[str, Any]:
        """处理纯文本输入。

        Args:
            text: 用户文本。
            emotion_detector: EmotionDetector 实例。
            persona_selector: PersonaSelector 实例。
            memory: Memory 实例。
            llm: LLMClient 实例。
            persona_name: 当前人格名称。

        Returns:
            dict: 处理结果。
        """
        self.stats["text_inputs"] += 1

        # 情绪检测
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

        return {
            "text_response": text_response,
            "modality": "text",
            "emotion": emotion,
            "persona_name": persona.name,
        }

    def process_audio(
        self,
        audio_path: str,
        emotion_detector: Any,
        persona_selector: Any,
        memory: Any,
        llm: Any,
    ) -> dict[str, Any]:
        """处理语音输入（stub）。"""
        self.stats["audio_inputs"] += 1
        # 简化的语音模拟
        transcribed = f"[语音转录] 文件: {Path(audio_path).name}"
        result = self.process_text(
            text=transcribed,
            emotion_detector=emotion_detector,
            persona_selector=persona_selector,
            memory=memory,
            llm=llm,
        )
        result["modality"] = "audio"
        result["transcribed_text"] = transcribed
        return result

    def process_image(
        self,
        image_path: str,
        emotion_detector: Any,
        persona_selector: Any,
        memory: Any,
        llm: Any,
        caption: str = "",
    ) -> dict[str, Any]:
        """处理图像输入（stub）。"""
        self.stats["image_inputs"] += 1
        # 简化的图像处理模拟
        desc = caption or f"[图像] 文件: {Path(image_path).name}"
        result = self.process_text(
            text=desc,
            emotion_detector=emotion_detector,
            persona_selector=persona_selector,
            memory=memory,
            llm=llm,
        )
        result["modality"] = "image"
        result["visual_emotion"] = "neutral"
        return result

    def _build_prompt(
        self, persona: Any, emotion: str, memory_ctx: str, short_ctx: str
    ) -> str:
        """构建 LLM system prompt。"""
        from emotion_detector import EmotionDetector

        return (
            f"你当前的身份是：{persona.name}（{persona.style}）\n"
            f"{persona.prompt}\n\n"
            f"【用户当前情绪】{EmotionDetector.emotion_cn_name(emotion)}\n"
            f"{EmotionDetector.emotion_reply_guide(emotion)}\n\n"
            f"【用户历史记忆】\n{memory_ctx}\n\n"
            f"【最近对话】\n{short_ctx}\n\n"
            f"请严格以上述人格的风格回应用户。"
        )
