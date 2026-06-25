"""s10 后端 — Emotion 路由"""
from fastapi import APIRouter
from schemas.emotion import EmotionDetectRequest, EmotionDetectResponse, EmotionStatsResponse
from services.emotion_service import detect_emotion, get_emotion_stats

router = APIRouter()


@router.post("/emotion/detect", response_model=EmotionDetectResponse)
def api_emotion_detect(req: EmotionDetectRequest):
    """检测文本情绪。"""
    return EmotionDetectResponse(**detect_emotion(req.text))


@router.get("/emotion/stats", response_model=EmotionStatsResponse)
def api_emotion_stats():
    """获取情绪统计。"""
    return EmotionStatsResponse(**get_emotion_stats())
