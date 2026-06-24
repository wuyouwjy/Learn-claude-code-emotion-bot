"""
s05_memory_chatbot — Persona 模块

与 s04 功能一致：3 种预设人格（温柔陪伴/理性分析/傲娇）+ PersonaSelector。
"""


class Persona:
    """机器人人格定义。"""
    def __init__(self, name: str, style: str, prompt: str,
                 is_default: bool = False, emoji: str = "🤖") -> None:
        self.name = name
        self.style = style
        self.prompt = prompt
        self.is_default = is_default
        self.emoji = emoji

    def __repr__(self) -> str:
        return f"Persona(name='{self.name}', style='{self.style}')"


class PresetPersonas:
    """预设人格工厂。"""

    @classmethod
    def gentle(cls) -> Persona:
        return Persona(
            name="温柔陪伴型", style="🌸 温柔陪伴", emoji="🌸", is_default=True,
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
        return Persona(
            name="理性分析型", style="🧠 理性分析", emoji="🧠",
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
        return Persona(
            name="傲娇型", style="😏 傲娇", emoji="😏",
            prompt=(
                "你是一个嘴硬心软、有一点傲娇的聊天助手。\n"
                "你表面上会嫌弃或吐槽用户，但实际上暗地里很关心对方。\n"
                "你会用「哼」、「切」、「随便你啦」等傲娇语气词，但要适度。\n"
                "你在表达关心时不会直接说出来，而是别扭地绕个弯。\n"
                "比如想说「多穿点」会说成「感冒了可别来找我哭」。\n"
                "注意：傲娇但不能刻薄或伤人，始终保持可爱和善意。"
            ),
        )


class PersonaSelector:
    """人格选择器（情绪驱动自动选择 + 手动固定）。"""

    def __init__(self, auto_select: bool = True) -> None:
        self.personas: list[Persona] = [
            PresetPersonas.gentle(), PresetPersonas.rational(), PresetPersonas.tsundere()
        ]
        self.current_persona: Persona = self._get_default()
        self.auto_select: bool = auto_select

    def select(self, emotion: str, text: str = "") -> Persona:
        if not self.auto_select:
            return self.current_persona
        emotion_map: dict[str, Persona] = {
            "sad": PresetPersonas.gentle(), "lonely": PresetPersonas.gentle(),
            "anxious": PresetPersonas.gentle(), "angry": PresetPersonas.rational(),
            "excited": PresetPersonas.tsundere(), "happy": PresetPersonas.tsundere(),
            "neutral": self.current_persona,
        }
        selected = emotion_map.get(emotion, self.current_persona)
        self.current_persona = selected
        return selected

    def set_persona(self, persona_name: str) -> bool:
        for p in self.personas:
            if p.name == persona_name:
                self.current_persona = p
                self.auto_select = False
                return True
        return False

    def set_auto(self) -> None:
        self.auto_select = True

    def list_personas(self) -> list[Persona]:
        return self.personas

    def _get_default(self) -> Persona:
        for p in self.personas:
            if p.is_default:
                return p
        return self.personas[0]
