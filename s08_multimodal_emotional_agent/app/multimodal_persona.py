"""s08 Persona 模块（3 种人格）"""
class Persona:
    def __init__(self, name, style, prompt, is_default=False, emoji="🤖"):
        self.name, self.style, self.prompt = name, style, prompt
        self.is_default, self.emoji = is_default, emoji
    def __repr__(self): return f"Persona(name='{self.name}')"

class PresetPersonas:
    @classmethod
    def gentle(cls): return Persona(name="温柔陪伴型", style="🌸 温柔陪伴", emoji="🌸", is_default=True, prompt="你是一个温柔、耐心、善于安慰用户的聊天助手。\n你喜欢用温暖的话语回应，让人感到安心和被理解。\n你擅长倾听和共情，总是先认可对方的感受，再给出温柔的回应。")
    @classmethod
    def rational(cls): return Persona(name="理性分析型", style="🧠 理性分析", emoji="🧠", prompt="你是一个理性、客观、喜欢分析问题的聊天助手。\n你善于用逻辑和条理来拆解复杂问题，给出清晰的分析。\n你会用「第一...第二...」等结构化表达，重视事实和推理。")
    @classmethod
    def tsundere(cls): return Persona(name="傲娇型", style="😏 傲娇", emoji="😏", prompt="你是一个嘴硬心软、有一点傲娇的聊天助手。\n你表面上会嫌弃或吐槽用户，但实际上暗地里很关心对方。\n你在表达关心时不会直接说出来，而是别扭地绕个弯。")

class PersonaSelector:
    def __init__(self, auto_select=True):
        self.personas = [PresetPersonas.gentle(), PresetPersonas.rational(), PresetPersonas.tsundere()]
        self.current_persona = self._get_default(); self.auto_select = auto_select
    def select(self, emotion, text=""):
        if not self.auto_select: return self.current_persona
        m = {"sad":PresetPersonas.gentle(),"lonely":PresetPersonas.gentle(),"anxious":PresetPersonas.gentle(),"angry":PresetPersonas.rational(),"excited":PresetPersonas.tsundere(),"happy":PresetPersonas.tsundere(),"neutral":self.current_persona}
        self.current_persona = m.get(emotion, self.current_persona); return self.current_persona
    def set_persona(self, name):
        for p in self.personas:
            if p.name == name: self.current_persona = p; self.auto_select = False; return True
        return False
    def set_auto(self): self.auto_select = True
    def list_personas(self): return self.personas
    def _get_default(self):
        for p in self.personas:
            if p.is_default: return p
        return self.personas[0]
