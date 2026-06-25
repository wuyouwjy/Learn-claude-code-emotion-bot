"""
s09_planner_agent — EmotionDetector 模块（情绪检测器）

基于 s08 的情绪检测器，保留 7 种情绪的规则匹配能力。
与 s08 相比：
  - 保持了相同的情绪词汇体系和检测逻辑
  - 精简了 LLM 模式支持（s09 以 Mock 为主）
  - 新增了基于任务的上下文情绪推断方法

7 种情绪：happy / sad / angry / anxious / neutral / excited / lonely
"""

from typing import Optional


class EmotionDetector:
    """情绪检测器（规则匹配 + 可选 LLM）。"""

    HAPPY, SAD, ANGRY, ANXIOUS = "happy", "sad", "angry", "anxious"
    NEUTRAL, EXCITED, LONELY = "neutral", "excited", "lonely"

    KEYWORD_DICT: dict = {
        HAPPY: [
            "开心", "高兴", "快乐", "幸福", "愉快", "哈哈", "嘻嘻", "嘿嘿",
            "太好了", "真棒", "不错", "满足", "欣慰", "舒心",
            "happy", "glad", "joy", "wonderful", "great",
        ],
        SAD: [
            "难过", "伤心", "悲伤", "悲哀", "哭", "流泪", "心碎", "失望",
            "沮丧", "灰心", "消沉", "低落", "抑郁", "心痛", "痛苦",
            "难受", "绝望", "无助", "委屈", "惨", "累死了", "emo",
            "sad", "unhappy", "cry", "heartbroken", "depressed",
        ],
        ANGRY: [
            "生气", "愤怒", "恼怒", "火大", "气死", "讨厌", "烦人",
            "可恶", "怒", "愤", "恨", "暴躁", "不爽", "无语", "恶心",
            "滚", "cnm", "妈的", "sb", "操", "靠",
            "angry", "mad", "furious", "rage", "hate",
        ],
        ANXIOUS: [
            "焦虑", "紧张", "担心", "害怕", "恐惧", "不安", "慌", "怕",
            "担忧", "忧虑", "忐忑", "着急", "揪心", "压力", "崩溃",
            "心慌", "不知所措",
            "anxious", "nervous", "worried", "afraid", "scared", "panic",
        ],
        EXCITED: [
            "激动", "兴奋", "期待", "热血", "亢奋", "迫不及待",
            "太棒了", "哇", "赞", "厉害", "牛", "绝了",
            "excited", "thrilled", "pumped", "amazing", "awesome",
        ],
        LONELY: [
            "孤独", "寂寞", "孤单", "一个人", "没人", "独处",
            "想念", "怀念", "思念", "无聊", "闷", "空虚",
            "lonely", "alone", "miss you", "miss",
        ],
    }

    def __init__(self, mode: str = "rule", llm_client: Optional[object] = None) -> None:
        """初始化情绪检测器。

        Args:
            mode: 检测模式（"rule" 或 "llm"）。
            llm_client: LLM 客户端（llm 模式需要）。
        """
        self.mode = mode
        self.llm_client = llm_client

    def detect(self, text: str) -> str:
        """检测文本中的情绪。

        Args:
            text: 用户输入文本。

        Returns:
            str: 情绪标签。
        """
        if not text or not text.strip():
            return self.NEUTRAL
        if self.mode == "llm" and self.llm_client:
            return self._detect_llm(text)
        return self._detect_rule(text)

    def _detect_rule(self, text: str) -> str:
        """基于关键词匹配的情绪检测。"""
        tl = text.lower()
        scores = {
            e: sum(len(k) for k in kw if k in tl)
            for e, kw in self.KEYWORD_DICT.items()
        }
        best = max(scores, key=lambda k: scores[k])
        return self.NEUTRAL if scores[best] == 0 else best

    def _detect_llm(self, text: str) -> str:
        """基于 LLM 的情绪检测。"""
        try:
            r = self.llm_client.chat(
                "选一个标签(happy/sad/angry/anxious/neutral/excited/lonely)，只返回标签：\n" + text
            )
            for e in [
                self.HAPPY, self.SAD, self.ANGRY, self.ANXIOUS,
                self.NEUTRAL, self.EXCITED, self.LONELY,
            ]:
                if e in r.strip().lower():
                    return e
            return self.NEUTRAL
        except Exception:
            return self._detect_rule(text)

    @classmethod
    def emotion_cn_name(cls, emotion: str) -> str:
        """获取情绪的中文名称（含 emoji）。"""
        return {
            "happy": "开心 😊",
            "sad": "难过 😢",
            "angry": "生气 😠",
            "anxious": "焦虑 😰",
            "neutral": "平静 😐",
            "excited": "兴奋 🤩",
            "lonely": "孤独 🥺",
        }.get(emotion, "未知")

    @classmethod
    def emotion_reply_guide(cls, emotion: str) -> str:
        """根据情绪获取回复风格指引。"""
        return {
            "happy": "用户心情很好，请以同样欢快、积极的语气回应。",
            "sad": "用户心情低落，请以温柔、安慰的语气回应。",
            "angry": "用户正在生气，请保持冷静、理解的语气。",
            "anxious": "用户感到焦虑不安，请以安抚、镇定的语气回应。",
            "neutral": "用户情绪平稳，以自然、友好的语气交流。",
            "excited": "用户非常兴奋，请以同样热情、有活力的语气回应。",
            "lonely": "用户感到孤独，请以温暖、陪伴的语气回应。",
        }.get(emotion, "以友善、热情的语气与用户交流。")
