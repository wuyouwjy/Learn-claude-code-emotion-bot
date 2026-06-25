"""s10 后端 schemas — Emotion 相关"""
from pydantic import BaseModel, Field


class EmotionDetectRequest(BaseModel):
    """情绪检测请求。"""
    text: str = Field(..., min_length=1)


class EmotionDetectResponse(BaseModel):
    """情绪检测响应。"""
    text: str
    emotion: str
    emotion_cn: str
    guide: str


class EmotionStatsResponse(BaseModel):
    """情绪统计响应。"""
    total_records: int
    distribution: dict[str, int]  # emotion → count
    trend: list[dict[str, str]]   # [{timestamp, emotion, trigger}]
    dominant: str
