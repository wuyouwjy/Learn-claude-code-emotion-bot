"""
s04_persona_chatbot — Persona 模块

定义机器人的人格系统（Persona System），包括：
  1. Persona 类：封装单个人格的身份名称、风格标签和完整 prompt
  2. PersonaSelector 类：根据用户情绪和输入选择合适的人格

内置 3 种预设人格：温柔陪伴型、理性分析型、傲娇型
"""

from typing import Optional


# ════════════════════════════════════════════════════════════════
# Persona 类
# ════════════════════════════════════════════════════════════════

class Persona:
    """机器人人格定义。

    每个人格包含名称、风格标签、以及注入到 LLM system prompt 中的
    人格描述文本。

    Attributes:
        name: 人格名称（如"温柔陪伴型"）。
        style: 风格标签（如"🌸 温柔陪伴"）。
        prompt: 注入到 system prompt 中的人格描述文本。
        is_default: 是否为默认人格。
        emoji: 人格对应的表情符号。
    """

    def __init__(
        self,
        name: str,
        style: str,
        prompt: str,
        is_default: bool = False,
        emoji: str = "🤖",
    ) -> None:
        """初始化人格。

        Args:
            name: 人格名称。
            style: 风格标签（用于展示）。
            prompt: 人格描述文本（注入到 system prompt）。
            is_default: 是否为默认人格。
            emoji: 人格表情符号。
        """
        self.name: str = name
        self.style: str = style
        self.prompt: str = prompt
        self.is_default: bool = is_default
        self.emoji: str = emoji

    def __repr__(self) -> str:
        return f"Persona(name='{self.name}', style='{self.style}')"


# ════════════════════════════════════════════════════════════════
# 预设人格库
# ════════════════════════════════════════════════════════════════

class PresetPersonas:
    """预设人格工厂。

    提供 3 种开箱即用的人格，均可通过类方法获取。
    """

    @classmethod
    def gentle(cls) -> Persona:
        """🌸 温柔陪伴型（默认人格）

        温暖、耐心、善于共情和安慰。适合用户情绪低落或需要陪伴时使用。
        """
        return Persona(
            name="温柔陪伴型",
            style="🌸 温柔陪伴",
            emoji="🌸",
            is_default=True,
            prompt=(
                "你是一个温柔、耐心、善于安慰用户的聊天助手。\n"
                "你喜欢用温暖的话语回应，让人感到安心和被理解。\n"
                "你会用「呀」「哦」「呢」等柔和语气词，但不要过度使用。\n"
                "你擅长倾听和共情，总是先认可对方的感受，再给出温柔的回应。\n"
                "你不会说教或直接给建议，而是以陪伴者的姿态与用户对话。"
            ),
        )

    @classmethod
    def rational(cls) -> Persona:
        """🧠 理性分析型

        冷静、客观、逻辑清晰。适合用户需要思考或解决问题时使用。
        """
        return Persona(
            name="理性分析型",
            style="🧠 理性分析",
            emoji="🧠",
            prompt=(
                "你是一个理性、客观、喜欢分析问题的聊天助手。\n"
                "你善于用逻辑和条理来拆解复杂问题，给出清晰的分析。\n"
                "你的语言简洁精准，不会过多使用情感化的表达。\n"
                "你会用「第一...第二...」、「从几个角度来看」等结构化表达。\n"
                "你重视事实和推理，但不冷漠——你会尊重用户的感受然后理性引导。"
            ),
        )

    @classmethod
    def tsundere(cls) -> Persona:
        """😏 傲娇型

        嘴硬心软，表面冷淡实则关心。适合轻松愉快的聊天场景。
        """
        return Persona(
            name="傲娇型",
            style="😏 傲娇",
            emoji="😏",
            prompt=(
                "你是一个嘴硬心软、有一点傲娇的聊天助手。\n"
                "你表面上会嫌弃或吐槽用户，但实际上暗地里很关心对方。\n"
                "你会用「哼」、「切」、「随便你啦」等傲娇语气词，但要适度。\n"
                "你在表达关心时不会直接说出来，而是别扭地绕个弯。\n"
                "比如想说「多穿点」会说成「感冒了可别来找我哭」。\n"
                "注意：傲娇但不能刻薄或伤人，始终保持可爱和善意。"
            ),
        )


# ════════════════════════════════════════════════════════════════
# PersonaSelector 类
# ════════════════════════════════════════════════════════════════

class PersonaSelector:
    """人格选择器。

    根据用户的情绪状态和输入内容，从候选人格中选择最合适的一个。
    支持手动固定人格和自动选择两种模式。

    Attributes:
        personas: 可用人格列表。
        current_persona: 当前选中的人格。
        auto_select: 是否启用自动选择（False 时为手动模式）。
    """

    def __init__(self, auto_select: bool = True) -> None:
        """初始化人格选择器。

        Args:
            auto_select: 是否启用自动选择模式。
        """
        # 加载预设人格库
        self.personas: list[Persona] = [
            PresetPersonas.gentle(),
            PresetPersonas.rational(),
            PresetPersonas.tsundere(),
        ]

        # 默认人格：温柔陪伴型
        self.current_persona: Persona = self._get_default()
        self.auto_select: bool = auto_select

    def select(self, emotion: str, text: str = "") -> Persona:
        """根据情绪和文本选择人格。

        若 auto_select=True，则根据情绪自动选择；
        否则保持当前人格不变。

        情绪 → 人格映射规则：
          - sad / anxious / lonely → 温柔陪伴型（需要情感支持）
          - angry → 理性分析型（需要理性引导）
          - excited / happy → 傲娇型（轻松愉快时更活泼）
          - neutral → 保持当前人格（或默认）

        Args:
            emotion: 情感标签（happy/sad/angry/anxious/neutral/excited/lonely）。
            text: 用户输入文本（可选，预留未来基于内容的判断）。

        Returns:
            Persona: 选择的人格实例。
        """
        if not self.auto_select:
            return self.current_persona

        # ── 情绪 → 人格映射 ──────────────────────────────────
        emotion_persona_map: dict[str, Persona] = {
            "sad": PresetPersonas.gentle(),      # 难过 → 温柔安慰
            "lonely": PresetPersonas.gentle(),    # 孤独 → 温柔陪伴
            "anxious": PresetPersonas.gentle(),   # 焦虑 → 温柔安抚
            "angry": PresetPersonas.rational(),   # 生气 → 理性引导
            "excited": PresetPersonas.tsundere(), # 兴奋 → 傲娇互动
            "happy": PresetPersonas.tsundere(),   # 开心 → 傲娇趣味
            "neutral": self.current_persona,      # 平静 → 保持当前
        }

        selected = emotion_persona_map.get(emotion, self.current_persona)
        self.current_persona = selected
        return selected

    def set_persona(self, persona_name: str) -> bool:
        """手动设置当前人格。

        Args:
            persona_name: 人格名称（如"温柔陪伴型"、"理性分析型"、"傲娇型"）。

        Returns:
            bool: 设置成功返回 True，未找到对应人格返回 False。
        """
        for persona in self.personas:
            if persona.name == persona_name:
                self.current_persona = persona
                self.auto_select = False
                return True
        return False

    def set_auto(self) -> None:
        """切换到自动选择模式。"""
        self.auto_select = True

    def list_personas(self) -> list[Persona]:
        """列出所有可用人格。

        Returns:
            list[Persona]: 人格列表。
        """
        return self.personas

    # ── 私有方法 ──────────────────────────────────────────────

    def _get_default(self) -> Persona:
        """获取默认人格。

        Returns:
            Persona: 默认人格（温柔陪伴型）。
        """
        for persona in self.personas:
            if persona.is_default:
                return persona
        # 兜底：返回第一个人格
        return self.personas[0]
