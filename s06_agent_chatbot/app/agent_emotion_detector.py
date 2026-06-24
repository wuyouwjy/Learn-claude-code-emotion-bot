"""
s06_agent_chatbot — EmotionDetector 模块

7 种情感分类：happy/sad/angry/anxious/neutral/excited/lonely。
"""

from typing import Optional


class EmotionDetector:
    HAPPY, SAD, ANGRY, ANXIOUS = "happy", "sad", "angry", "anxious"
    NEUTRAL, EXCITED, LONELY = "neutral", "excited", "lonely"

    KEYWORD_DICT: dict = {
        HAPPY: ["开心", "高兴", "快乐", "幸福", "愉快", "哈哈", "嘻嘻", "嘿嘿",
                 "太好了", "真棒", "不错", "满足", "欣慰", "舒心",
                 "happy", "glad", "joy", "wonderful", "great"],
        SAD: ["难过", "伤心", "悲伤", "悲哀", "哭", "流泪", "心碎", "失望",
               "沮丧", "灰心", "消沉", "低落", "抑郁", "心痛", "痛苦",
               "sad", "unhappy", "cry", "heartbroken", "depressed"],
        ANGRY: ["生气", "愤怒", "恼怒", "火大", "气死", "讨厌", "烦人", "可恶",
                "怒", "愤", "恨", "暴躁", "不爽",
                "angry", "mad", "furious", "rage", "hate"],
        ANXIOUS: ["焦虑", "紧张", "担心", "害怕", "恐惧", "不安", "慌", "怕",
                  "担忧", "忧虑", "忐忑", "着急", "揪心",
                  "anxious", "nervous", "worried", "afraid", "scared", "panic"],
        EXCITED: ["激动", "兴奋", "期待", "热血", "亢奋", "迫不及待",
                  "太棒了", "哇", "赞", "厉害",
                  "excited", "thrilled", "pumped", "amazing", "awesome"],
        LONELY: ["孤独", "寂寞", "孤单", "一个人", "没人", "独处",
                 "想念", "怀念", "思念", "无聊", "闷",
                 "lonely", "alone", "miss you", "miss"],
    }

    def __init__(self, mode: str = "rule", llm_client: Optional[object] = None) -> None:
        self.mode = mode
        self.llm_client = llm_client

    def detect(self, text: str) -> str:
        if not text or not text.strip():
            return self.NEUTRAL
        if self.mode == "llm" and self.llm_client is not None:
            return self._detect_llm(text)
        return self._detect_rule(text)

    def set_mode(self, mode: str) -> None:
        if mode not in ("rule", "llm"):
            raise ValueError(f"不支持的模式: {mode}")
        self.mode = mode

    def _detect_rule(self, text: str) -> str:
        tl = text.lower()
        scores = {e: sum(len(k) for k in kw if k in tl) for e, kw in self.KEYWORD_DICT.items()}
        best = max(scores, key=lambda k: scores[k])
        return self.NEUTRAL if scores[best] == 0 else best

    def _detect_llm(self, text: str) -> str:
        try:
            r = self.llm_client.chat(
                "从 happy/sad/angry/anxious/neutral/excited/lonely 选一个标签，只返回标签：\n" + text
            ).strip().lower()
            for e in [self.HAPPY, self.SAD, self.ANGRY, self.ANXIOUS, self.NEUTRAL, self.EXCITED, self.LONELY]:
                if e in r:
                    return e
            return self.NEUTRAL
        except Exception:
            return self._detect_rule(text)

    @classmethod
    def emotion_cn_name(cls, emotion: str) -> str:
        return {
            cls.HAPPY: "开心 😊", cls.SAD: "难过 😢", cls.ANGRY: "生气 😠",
            cls.ANXIOUS: "焦虑 😰", cls.NEUTRAL: "平静 😐",
            cls.EXCITED: "兴奋 🤩", cls.LONELY: "孤独 🥺",
        }.get(emotion, "未知")

    @classmethod
    def emotion_reply_guide(cls, emotion: str) -> str:
        return {
            cls.HAPPY: "用户心情很好，请以同样欢快、积极的语气回应，可以适当分享喜悦。",
            cls.SAD: "用户心情低落，请以温柔、安慰的语气回应，表达共情和支持，不要过于轻快。",
            cls.ANGRY: "用户正在生气，请保持冷静、理解的语气，先认可对方的情绪，再温和引导。",
            cls.ANXIOUS: "用户感到焦虑不安，请以安抚、镇定的语气回应，提供安全感，帮助缓解紧张。",
            cls.NEUTRAL: "用户情绪平稳，以自然、友好的语气正常交流。",
            cls.EXCITED: "用户非常兴奋，请以同样热情、有活力的语气回应，和用户一起分享激动。",
            cls.LONELY: "用户感到孤独，请以温暖、陪伴的语气回应，让用户感到被关心和重视。",
        }.get(emotion, "以友善、热情的语气与用户交流。")
