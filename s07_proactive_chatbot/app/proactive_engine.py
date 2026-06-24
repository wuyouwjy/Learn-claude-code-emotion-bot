"""
s07_proactive_chatbot — ProactiveEngine 模块

实现主动陪伴系统（Proactive Emotional Agent），让机器人能够：
  1. 情绪趋势分析 — 检测连续负面情绪并主动安慰
  2. 记忆驱动激活 — 发现关键词触发主动关心
  3. 时间感知问候 — 根据时段发起问候
  4. 频率控制 — 避免过度打扰用户

核心设计理念：
  - 被动模式（默认）：用户说话 → 机器人回应
  - 主动模式：机器人判断条件满足 → 主动发起对话
"""

from datetime import datetime, timedelta
from typing import Any, Optional


class ProactiveEngine:
    """主动陪伴引擎。

    分析用户情绪历史和记忆数据，在满足触发条件时
    主动生成关怀消息，让机器人从"被动回复"升级为"主动陪伴"。

    Attributes:
        memory: Memory 实例（用于读取情绪历史 + 用户画像）。
        emotion_detector: EmotionDetector 实例。
        persona_selector: PersonaSelector 实例。
        llm: LLMClient 实例（用于生成主动消息）。
        last_proactive_time: 上次主动发言的时间。
        cooldown_seconds: 主动发言的最小间隔（秒）。
        consecutive_negative_threshold: 连续负面情绪触发阈值。
    """

    def __init__(
        self,
        memory: Any,
        emotion_detector: Any,
        persona_selector: Any,
        llm: Any,
        cooldown_seconds: int = 120,
    ) -> None:
        """初始化主动陪伴引擎。

        Args:
            memory: Memory 实例。
            emotion_detector: EmotionDetector 实例。
            persona_selector: PersonaSelector 实例。
            llm: LLMClient 实例。
            cooldown_seconds: 主动发言冷却时间（默认 120 秒）。
        """
        self.memory = memory
        self.emotion_detector = emotion_detector
        self.persona_selector = persona_selector
        self.llm = llm
        self.cooldown_seconds = cooldown_seconds
        self.consecutive_negative_threshold = 3

        # 状态追踪
        self.last_proactive_time: Optional[datetime] = None
        self.negative_emotions = {"sad", "angry", "anxious", "lonely"}
        self._trigger_reason: str = ""  # 上一次触发的原因

    # ── 核心判断 ──────────────────────────────────────────────

    def should_proactive_talk(self, current_time: Optional[datetime] = None) -> bool:
        """判断当前是否应该主动发起对话。

        按优先级检查多个触发条件：
          1. 冷却检查 — 距上次主动发言不足 cooldown 秒 → 不触发
          2. 连续负面情绪 — 最近 N 轮连续负面 → 触发
          3. 记忆压力关键词 — 记忆中存在压力相关词 → 触发
          4. 时间问候 — 首次进入对话 / 间隔很久 → 触发

        Args:
            current_time: 当前时间（测试时可传入固定值）。

        Returns:
            bool: 是否应该主动发言。
        """
        now = current_time or datetime.now()

        # ── 冷却检查 ──────────────────────────────────────────
        if self.last_proactive_time is not None:
            elapsed = (now - self.last_proactive_time).total_seconds()
            if elapsed < self.cooldown_seconds:
                return False

        # ── 触发 1：连续负面情绪 ───────────────────────────────
        if self._check_consecutive_negative():
            self._trigger_reason = "consecutive_negative"
            return True

        # ── 触发 2：记忆中的压力关键词 ─────────────────────────
        if self._check_memory_stress():
            self._trigger_reason = "memory_stress"
            return True

        # ── 触发 3：时间感知问候 ───────────────────────────────
        if self._check_time_greeting(now):
            self._trigger_reason = "time_greeting"
            return True

        return False

    def generate_proactive_message(self) -> str:
        """根据触发原因生成主动关怀消息。

        不同触发原因对应不同的消息策略：
          - consecutive_negative → 温暖安慰
          - memory_stress → 关心工作/学习状态
          - time_greeting → 时段问候

        Returns:
            str: 主动生成的关怀消息。
        """
        # 获取当前人格（用于风格一致）
        persona = self.persona_selector.current_persona
        emotion_trend = self.analyze_emotion_trend()

        # 构建主动消息的 prompt
        prompt = self._build_proactive_prompt(persona, emotion_trend)
        message = self.llm.chat("请主动向用户说一句话", system_prompt=prompt)

        # 记录本次主动发言时间
        self.last_proactive_time = datetime.now()

        return message.strip()

    # ── 情绪趋势分析 ──────────────────────────────────────────

    def analyze_emotion_trend(self, lookback: int = 5) -> dict[str, Any]:
        """分析最近 N 条情绪记录的趋势。

        Args:
            lookback: 回溯的记录条数。

        Returns:
            dict: {
                "recent_emotions": ["sad", "sad", "angry", ...],
                "dominant_emotion": "sad",
                "negative_ratio": 0.8,
                "trend": "worsening" | "improving" | "stable",
                "consecutive_negative": 3,
            }
        """
        history = self.memory.long_term.get("emotion_history", [])
        recent = history[-lookback:] if len(history) > lookback else history

        if not recent:
            return {
                "recent_emotions": [],
                "dominant_emotion": "neutral",
                "negative_ratio": 0.0,
                "trend": "stable",
                "consecutive_negative": 0,
            }

        emotions = [e["emotion"] for e in recent]
        negative_count = sum(1 for e in emotions if e in self.negative_emotions)
        negative_ratio = negative_count / len(emotions)

        # 主导情绪（出现次数最多的）
        from collections import Counter
        dominant = Counter(emotions).most_common(1)[0][0]

        # 趋势判断：比较前后两半
        mid = len(emotions) // 2
        first_half_neg = sum(1 for e in emotions[:mid] if e in self.negative_emotions) / max(mid, 1)
        second_half_neg = sum(1 for e in emotions[mid:] if e in self.negative_emotions) / max(len(emotions) - mid, 1)
        if second_half_neg > first_half_neg + 0.2:
            trend = "worsening"
        elif second_half_neg < first_half_neg - 0.2:
            trend = "improving"
        else:
            trend = "stable"

        # 连续负面计数
        consecutive = 0
        for e in reversed(emotions):
            if e in self.negative_emotions:
                consecutive += 1
            else:
                break

        return {
            "recent_emotions": emotions,
            "dominant_emotion": dominant,
            "negative_ratio": round(negative_ratio, 2),
            "trend": trend,
            "consecutive_negative": consecutive,
        }

    # ── 触发条件检测（私有）───────────────────────────────────

    def _check_consecutive_negative(self) -> bool:
        """检查是否存在连续负面情绪。

        Returns:
            bool: 连续负面情绪数 >= 阈值时返回 True。
        """
        trend = self.analyze_emotion_trend()
        return trend["consecutive_negative"] >= self.consecutive_negative_threshold

    def _check_memory_stress(self) -> bool:
        """检查记忆中的压力/负面关键词。

        扫描用户画像中的偏好、话题、事件，
        如果包含压力相关关键词则触发。

        Returns:
            bool: 存在压力关键词时返回 True。
        """
        stress_keywords = [
            "压力", "忙", "累", "加班", "考试", "面试",
            "焦虑", "烦躁", "失眠", "熬夜", "项目", "截止",
            "stress", "busy", "tired", "deadline",
        ]

        profile = self.memory.long_term.get("user_profile", {})
        # 检查偏好和话题
        search_text = " ".join(
            profile.get("preferences", []) + profile.get("topics", [])
        ).lower()

        for kw in stress_keywords:
            if kw in search_text:
                return True

        # 检查最近事件
        events = self.memory.long_term.get("important_events", [])
        for ev in events[-3:]:
            for kw in stress_keywords:
                if kw in ev.get("event", "").lower():
                    return True

        return False

    def _check_time_greeting(self, now: datetime) -> bool:
        """检查是否应该发起时间问候。

        条件：
          - 这是首次主动发言（last_proactive_time 为 None）
          - 或者距上次会话已超过 30 分钟（模拟"重新上线"）

        Args:
            now: 当前时间。

        Returns:
            bool: 应发送时间问候时返回 True。
        """
        # 首次主动发言 → 触发问候
        if self.last_proactive_time is None:
            return True

        # 距上次主动发言超过 30 分钟 → 触发"重新问候"
        elapsed = (now - self.last_proactive_time).total_seconds()
        return elapsed > 1800  # 30 分钟

    # ── Prompt 构建 ───────────────────────────────────────────

    def _build_proactive_prompt(self, persona: Any, trend: dict) -> str:
        """构建主动消息生成的 system prompt。

        融合人格风格 + 情绪趋势分析结果，
        让 LLM 生成符合人设的主动关怀消息。

        Args:
            persona: 当前人格。
            trend: 情绪趋势分析结果。

        Returns:
            str: 主动消息生成的 system prompt。
        """
        reason_cn = {
            "consecutive_negative": "用户最近连续表现出负面情绪",
            "memory_stress": "记忆显示用户可能正面临压力",
            "time_greeting": "这是一个合适的问候时机",
        }.get(self._trigger_reason, "主动关心用户")

        emotion_hint = ""
        if trend["dominant_emotion"] in self.negative_emotions:
            emotion_hint = f"用户最近主要情绪是 {trend['dominant_emotion']}，"
        if trend["trend"] == "worsening":
            emotion_hint += "情绪有恶化趋势，需要更多关心。"

        return (
            f"你当前的身份是：{persona.name}（{persona.style}）\n"
            f"{persona.prompt}\n\n"
            f"【主动发言场景】\n"
            f"触发原因：{reason_cn}\n"
            f"{emotion_hint}\n\n"
            f"请以该人格的风格主动向用户说一句关怀的话。\n"
            f"要求：\n"
            f"  1. 自然、不做作，像是朋友间的关心\n"
            f"  2. 1-2 句话即可，不要冗长\n"
            f"  3. 严格保持人格风格一致\n"
            f"  4. 不要以'我注意到...'等机械口吻开头\n"
            f"只输出你要说的话，不要加任何前缀或解释。"
        )

    @property
    def trigger_reason(self) -> str:
        """上一次触发的原因。"""
        return self._trigger_reason
