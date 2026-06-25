"""s10 后端 — Emotion 服务"""
from __future__ import annotations

from services.context import get_chatbot, increment_api_calls


def detect_emotion(text: str) -> dict:
    """检测文本情绪。"""
    increment_api_calls()
    bot = get_chatbot()
    emotion = bot.emotion_detector.detect(text)
    from emotion_detector import EmotionDetector
    return {
        "text": text,
        "emotion": emotion,
        "emotion_cn": EmotionDetector.emotion_cn_name(emotion),
        "guide": EmotionDetector.emotion_reply_guide(emotion),
    }


def get_emotion_stats() -> dict:
    """获取情绪统计。"""
    bot = get_chatbot()
    history = bot.memory.long_term.get("emotion_history", [])
    distribution: dict[str, int] = {}
    for entry in history:
        e = entry.get("emotion", "neutral")
        distribution[e] = distribution.get(e, 0) + 1

    # 主导情绪
    dominant = max(distribution, key=distribution.get) if distribution else "neutral"

    return {
        "total_records": len(history),
        "distribution": distribution,
        "trend": history[-30:],  # 最近 30 条
        "dominant": dominant,
    }
