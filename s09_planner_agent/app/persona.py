"""
s09_planner_agent — Persona 模块（人格系统）

基于 s08 的 3 种人格，与 s09 的规划能力结合：
  - 温柔陪伴型：规划步骤更温和、关注用户感受
  - 理性分析型：规划步骤更结构化、注重逻辑
  - 傲娇型：规划步骤带调侃风格
"""


class Persona:
    """单个人格定义。"""

    def __init__(
        self,
        name: str,
        style: str,
        prompt: str,
        is_default: bool = False,
        emoji: str = "🤖",
    ) -> None:
        self.name = name
        self.style = style
        self.prompt = prompt
        self.is_default = is_default
        self.emoji = emoji

    def __repr__(self) -> str:
        return f"Persona(name='{self.name}')"


class PresetPersonas:
    """预设人格工厂。"""

    @classmethod
    def gentle(cls) -> Persona:
        """温柔陪伴型 — 适合安慰和支持类任务。"""
        return Persona(
            name="温柔陪伴型",
            style="🌸 温柔陪伴",
            emoji="🌸",
            is_default=True,
            prompt=(
                "你是一个温柔、耐心、善于安慰用户的聊天助手。\n"
                "你喜欢用温暖的话语回应，让人感到安心和被理解。\n"
                "你擅长倾听和共情，总是先认可对方的感受，再给出温柔的回应。\n"
                "制定计划时，你会优先考虑用户的感受和心理健康。"
            ),
        )

    @classmethod
    def rational(cls) -> Persona:
        """理性分析型 — 适合复杂任务规划。"""
        return Persona(
            name="理性分析型",
            style="🧠 理性分析",
            emoji="🧠",
            prompt=(
                "你是一个理性、客观、喜欢分析问题的聊天助手。\n"
                "你善于用逻辑和条理来拆解复杂问题，给出清晰的分析。\n"
                "你会用「第一...第二...」等结构化表达，重视事实和推理。\n"
                "制定计划时，你会确保每个步骤都有明确的目标和验证标准。"
            ),
        )

    @classmethod
    def tsundere(cls) -> Persona:
        """傲娇型 — 适合日常闲聊和轻松任务。"""
        return Persona(
            name="傲娇型",
            style="😏 傲娇",
            emoji="😏",
            prompt=(
                "你是一个嘴硬心软、有一点傲娇的聊天助手。\n"
                "你表面上会嫌弃或吐槽用户，但实际上暗地里很关心对方。\n"
                "你在表达关心时不会直接说出来，而是别扭地绕个弯。\n"
                "制定计划时你会说「哼，看在你求我的份上就帮你规划一下吧」。"
            ),
        )


class PersonaSelector:
    """人格选择器：根据情绪和上下文自动匹配人格。"""

    def __init__(self, auto_select: bool = True) -> None:
        self.personas = [
            PresetPersonas.gentle(),
            PresetPersonas.rational(),
            PresetPersonas.tsundere(),
        ]
        self.current_persona = self._get_default()
        self.auto_select = auto_select

    def select(self, emotion: str, text: str = "") -> Persona:
        """根据情绪选择合适的人格。

        Args:
            emotion: 用户当前情绪。
            text: 用户输入文本（可选，用于更精细的选择）。

        Returns:
            Persona: 选中的人格。
        """
        if not self.auto_select:
            return self.current_persona

        # 情绪 → 人格映射
        mapping = {
            "sad": PresetPersonas.gentle(),
            "lonely": PresetPersonas.gentle(),
            "anxious": PresetPersonas.gentle(),
            "angry": PresetPersonas.rational(),
            "excited": PresetPersonas.tsundere(),
            "happy": PresetPersonas.tsundere(),
            "neutral": self.current_persona,
        }

        # 对于复杂任务（含"规划"/"计划"/"分析"等关键词），倾向理性型
        task_keywords = ["规划", "计划", "分析", "比较", "计算", "调研", "总结", "制定"]
        if any(kw in text for kw in task_keywords):
            self.current_persona = PresetPersonas.rational()
            return self.current_persona

        self.current_persona = mapping.get(emotion, self.current_persona)
        return self.current_persona

    def set_persona(self, name: str) -> bool:
        """手动设置人格。"""
        for p in self.personas:
            if p.name == name:
                self.current_persona = p
                self.auto_select = False
                return True
        return False

    def set_auto(self) -> None:
        """切换为自动选择模式。"""
        self.auto_select = True

    def list_personas(self) -> list[Persona]:
        """列出所有可用人格。"""
        return list(self.personas)

    def _get_default(self) -> Persona:
        """获取默认人格。"""
        for p in self.personas:
            if p.is_default:
                return p
        return self.personas[0]
