"""
s08_multimodal_emotional_agent — Image Emotion Detector 模块

从图像中检测人脸表情/场景情绪。
默认使用模拟实现（基于文件名规则匹配），
预留接入 FER / DeepFace / OpenCV 等真实引擎的扩展接口。

支持的情感（5 种面部表情 + 场景情绪）：
  happy, sad, angry, surprised, neutral
"""

import os
from pathlib import Path
from typing import Optional


class ImageEmotionDetector:
    """图像情绪检测器。

    当前为模拟实现：根据图像文件名推断情绪。
    未来可替换为 FER、DeepFace 等真实视觉情感识别模型。

    扩展接口：
      - detect_file(image_path) → dict
      - 只需替换此方法即可接入真实模型
    """

    # ── 支持的情感标签 ────────────────────────────────────────
    HAPPY: str = "happy"
    SAD: str = "sad"
    ANGRY: str = "angry"
    SURPRISED: str = "surprised"
    NEUTRAL: str = "neutral"

    # ── 模拟文件名 → 情感映射 ─────────────────────────────────
    MOCK_IMAGE_MAP: dict[str, dict] = {
        "happy_face.jpg": {"emotion": "happy", "confidence": 0.92, "source": "filename_match"},
        "sad_face.jpg": {"emotion": "sad", "confidence": 0.88, "source": "filename_match"},
        "angry_face.jpg": {"emotion": "angry", "confidence": 0.90, "source": "filename_match"},
        "surprised_face.jpg": {"emotion": "surprised", "confidence": 0.85, "source": "filename_match"},
        "neutral_face.jpg": {"emotion": "neutral", "confidence": 0.95, "source": "filename_match"},
        "smile.jpg": {"emotion": "happy", "confidence": 0.91, "source": "keyword_match"},
        "cry.jpg": {"emotion": "sad", "confidence": 0.87, "source": "keyword_match"},
    }

    # 文件名关键词 → 情感映射（部分匹配）
    KEYWORD_EMOTION_MAP: dict[str, str] = {
        "happy": "happy", "smile": "happy", "笑": "happy", "开心": "happy",
        "sad": "sad", "cry": "sad", "哭": "sad", "难过": "sad",
        "angry": "angry", "怒": "angry", "生气": "angry",
        "surprise": "surprised", "惊讶": "surprised", "震惊": "surprised",
        "neutral": "neutral", "平静": "neutral", "正常": "neutral",
    }

    def __init__(self, engine: str = "mock") -> None:
        """初始化图像情绪检测器。

        Args:
            engine: 引擎类型，"mock"（默认）或未来支持的 "fer"/"deepface"/"opencv" 等。
        """
        self.engine: str = engine

    def detect_file(self, image_path: str) -> dict:
        """检测图像中的情绪。

        Args:
            image_path: 图像文件路径（.jpg / .png 等）。

        Returns:
            dict: {
                "emotion": "happy",
                "confidence": 0.92,
                "source": "filename_match" | "keyword_match" | "default",
                "image_path": "...",
            }
        """
        if self.engine == "mock":
            return self._mock_detect(image_path)
        else:
            return self._real_detect(image_path)

    def detect(self, image_path: str = "", image_data: Optional[bytes] = None) -> dict:
        """通用图像情绪检测入口。

        Args:
            image_path: 图像文件路径。
            image_data: 图像二进制数据（预留）。

        Returns:
            dict: 检测结果。
        """
        if image_path:
            return self.detect_file(image_path)
        if image_data:
            return {
                "emotion": self.NEUTRAL,
                "confidence": 0.5,
                "source": "binary_data_placeholder",
                "image_path": "",
            }
        return {"emotion": self.NEUTRAL, "confidence": 0.0, "source": "no_input", "image_path": ""}

    # ── 模拟实现 ──────────────────────────────────────────────

    def _mock_detect(self, image_path: str) -> dict:
        """模拟图像情绪识别。

        匹配逻辑：
          1. 精确文件名匹配 → 直接返回
          2. 文件名关键词匹配 → 返回对应情绪
          3. 默认 → neutral
        """
        filename = os.path.basename(image_path).lower()

        # 精确匹配
        if filename in self.MOCK_IMAGE_MAP:
            result = dict(self.MOCK_IMAGE_MAP[filename])
            result["image_path"] = image_path
            return result

        # 关键词匹配
        for keyword, emotion in self.KEYWORD_EMOTION_MAP.items():
            if keyword in filename:
                return {
                    "emotion": emotion,
                    "confidence": 0.82,
                    "source": "keyword_match",
                    "image_path": image_path,
                }

        # 默认
        return {
            "emotion": self.NEUTRAL,
            "confidence": 0.5,
            "source": "default",
            "image_path": image_path,
        }

    # ── 真实引擎接口（预留）───────────────────────────────────

    def _real_detect(self, image_path: str) -> dict:
        """真实图像情绪识别接口（预留）。

        未来接入 FER / DeepFace 等模型时在此实现。

        示例（接入 DeepFace）：
            from deepface import DeepFace
            result = DeepFace.analyze(img_path=image_path, actions=['emotion'])
            return {
                "emotion": result[0]['dominant_emotion'],
                "confidence": result[0]['emotion'][result[0]['dominant_emotion']] / 100,
                "source": "deepface",
                "image_path": image_path,
            }
        """
        return self._mock_detect(image_path)

    # ── 辅助方法 ──────────────────────────────────────────────

    @classmethod
    def emotion_to_text_emotion(cls, visual_emotion: str) -> str:
        """将视觉情绪标签映射为文本情绪系统标签。

        5 种视觉情绪 → 7 种文本情绪：
          happy → happy, sad → sad, angry → angry,
          surprised → excited, neutral → neutral

        Args:
            visual_emotion: 视觉情感标签。

        Returns:
            str: 文本情感标签。
        """
        mapping = {
            "happy": "happy",
            "sad": "sad",
            "angry": "angry",
            "surprised": "excited",
            "neutral": "neutral",
        }
        return mapping.get(visual_emotion, "neutral")
