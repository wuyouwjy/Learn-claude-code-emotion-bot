"""
s03_emotion_chatbot — EmotionDetector 模块

实现情感识别功能，支持两种检测模式：
  1. rule 模式（默认）：基于关键词词典的规则匹配
  2. llm  模式：调用大模型进行情感分类（需 LLMClient）

支持的情感类别（7 种）：
  happy, sad, angry, anxious, neutral, excited, lonely
"""

from typing import Optional


class EmotionDetector:
    """情感检测器。

    对用户输入文本进行情感分类，返回 7 种情感标签之一。
    默认使用规则匹配（rule-based），可通过 set_mode() 切换为 LLM 模式。
    """

    # ── 情感类别常量 ──────────────────────────────────────────
    HAPPY: str = "happy"
    SAD: str = "sad"
    ANGRY: str = "angry"
    ANXIOUS: str = "anxious"
    NEUTRAL: str = "neutral"
    EXCITED: str = "excited"
    LONELY: str = "lonely"

    # ── 关键词词典 ─────────────────────────────────────────────
    # 每个情感对应一组触发关键词（包含中文和英文）
    KEYWORD_DICT: dict = {
        HAPPY: [
            "开心", "高兴", "快乐", "幸福", "愉快", "哈哈", "嘻嘻", "嘿嘿",
            "太好了", "真棒", "不错", "满足", "欣慰", "舒心",
            "happy", "glad", "joy", "wonderful", "great",
        ],
        SAD: [
            "难过", "伤心", "悲伤", "悲哀", "哭", "流泪", "心碎", "失望",
            "沮丧", "灰心", "消沉", "低落", "抑郁", "心痛", "痛苦",
            "sad", "unhappy", "cry", "heartbroken", "depressed",
        ],
        ANGRY: [
            "生气", "愤怒", "恼怒", "火大", "气死", "讨厌", "烦人", "可恶",
            "怒", "愤", "恨", "暴躁", "不爽",
            "angry", "mad", "furious", "rage", "hate",
        ],
        ANXIOUS: [
            "焦虑", "紧张", "担心", "害怕", "恐惧", "不安", "慌", "怕",
            "担忧", "忧虑", "忐忑", "着急", "揪心",
            "anxious", "nervous", "worried", "afraid", "scared", "panic",
        ],
        EXCITED: [
            "激动", "兴奋", "期待", "热血", "亢奋", "迫不及待",
            "太棒了", "哇", "赞", "厉害",
            "excited", "thrilled", "pumped", "amazing", "awesome",
        ],
        LONELY: [
            "孤独", "寂寞", "孤单", "一个人", "没人", "独处",
            "想念", "怀念", "思念", "无聊", "闷",
            "lonely", "alone", "miss you", "miss",
        ],
    }

    def __init__(self, mode: str = "rule", llm_client: Optional[object] = None) -> None:
        """初始化情感检测器。

        Args:
            mode: 检测模式，"rule"（规则匹配）或 "llm"（大模型分类）。
            llm_client: LLMClient 实例，仅在 mode="llm" 时需要。
        """
        self.mode: str = mode
        self.llm_client: Optional[object] = llm_client

    def detect(self, text: str) -> str:
        """检测输入文本的情感类别。

        Args:
            text: 用户输入的原始文本。

        Returns:
            str: 情感标签（happy / sad / angry / anxious / neutral / excited / lonely）。
        """
        if not text or not text.strip():
            return self.NEUTRAL

        if self.mode == "llm" and self.llm_client is not None:
            return self._detect_llm(text)
        else:
            return self._detect_rule(text)

    def set_mode(self, mode: str) -> None:
        """切换检测模式。

        Args:
            mode: "rule" 或 "llm"。
        """
        if mode not in ("rule", "llm"):
            raise ValueError(f"不支持的模式: {mode}，可选值为 'rule' 或 'llm'")
        self.mode = mode

    # ── 私有方法 ──────────────────────────────────────────────

    def _detect_rule(self, text: str) -> str:
        """规则模式：基于关键词词典匹配情感。

        遍历所有情感类别的关键词，计算每种情感的匹配得分。
        返回得分最高的情感标签；若所有情感得分均为 0，返回 neutral。

        Args:
            text: 预处理后的用户输入文本。

        Returns:
            str: 情感标签。
        """
        text_lower: str = text.lower()
        scores: dict[str, int] = {}

        for emotion, keywords in self.KEYWORD_DICT.items():
            score: int = 0
            for keyword in keywords:
                if keyword in text_lower:
                    # 关键词越长，权重越高
                    score += len(keyword)
            scores[emotion] = score

        # 找出得分最高的情感
        best_emotion: str = max(scores, key=lambda k: scores[k])

        # 如果最高分为 0，说明没有命中任何关键词 → neutral
        if scores[best_emotion] == 0:
            return self.NEUTRAL

        return best_emotion

    def _detect_llm(self, text: str) -> str:
        """LLM 模式：调用大模型进行情感分类。

        通过构造分类 prompt，让 LLM 将文本归入 7 种情感之一。
        仅在 mode="llm" 且有 llm_client 时调用。

        Args:
            text: 用户输入的原始文本。

        Returns:
            str: 情感标签。
        """
        classification_prompt: str = (
            "你是一个情感分析专家。请分析以下用户消息的情感，"
            "从以下 7 个标签中选择最合适的一个返回，只返回标签本身，不要返回其他内容：\n"
            "happy, sad, angry, anxious, neutral, excited, lonely\n\n"
            f"用户消息：{text}\n\n"
            "情感标签："
        )

        try:
            result: str = self.llm_client.chat(classification_prompt)
            # 从 LLM 返回中提取有效标签
            result_clean: str = result.strip().lower()
            valid_emotions = [
                self.HAPPY, self.SAD, self.ANGRY, self.ANXIOUS,
                self.NEUTRAL, self.EXCITED, self.LONELY,
            ]
            for emo in valid_emotions:
                if emo in result_clean:
                    return emo
            return self.NEUTRAL
        except Exception:
            # LLM 调用失败时回退到规则模式
            return self._detect_rule(text)

    # ── 辅助方法 ──────────────────────────────────────────────

    @classmethod
    def emotion_cn_name(cls, emotion: str) -> str:
        """获取情感的中文名称。

        Args:
            emotion: 情感标签。

        Returns:
            str: 对应的中文名称。
        """
        name_map: dict[str, str] = {
            cls.HAPPY: "开心 😊",
            cls.SAD: "难过 😢",
            cls.ANGRY: "生气 😠",
            cls.ANXIOUS: "焦虑 😰",
            cls.NEUTRAL: "平静 😐",
            cls.EXCITED: "兴奋 🤩",
            cls.LONELY: "孤独 🥺",
        }
        return name_map.get(emotion, "未知")

    @classmethod
    def emotion_reply_guide(cls, emotion: str) -> str:
        """获取针对某情感的建议回复风格。

        用于在 system prompt 中指导 LLM 调整回复语气。

        Args:
            emotion: 情感标签。

        Returns:
            str: 回复风格指导。
        """
        guide_map: dict[str, str] = {
            cls.HAPPY: "用户心情很好，请以同样欢快、积极的语气回应，可以适当分享喜悦。",
            cls.SAD: "用户心情低落，请以温柔、安慰的语气回应，表达共情和支持，不要过于轻快。",
            cls.ANGRY: "用户正在生气，请保持冷静、理解的语气，先认可对方的情绪，再温和引导。",
            cls.ANXIOUS: "用户感到焦虑不安，请以安抚、镇定的语气回应，提供安全感，帮助缓解紧张。",
            cls.NEUTRAL: "用户情绪平稳，以自然、友好的语气正常交流。",
            cls.EXCITED: "用户非常兴奋，请以同样热情、有活力的语气回应，和用户一起分享激动。",
            cls.LONELY: "用户感到孤独，请以温暖、陪伴的语气回应，让用户感到被关心和重视。",
        }
        return guide_map.get(emotion, "以友善、热情的语气与用户交流。")
