"""
s04_persona_chatbot — ChatBot 类（人格增强版）

在 s03 的情感识别基础上新增人格系统（Persona System）：
  1. 用户输入 → EmotionDetector 检测情感
  2. PersonaSelector 根据情绪选择人格
  3. 构建 persona + emotion 融合的 system prompt
  4. LLMClient 以指定人格风格生成回复

这是当前 04EmotionBot 最完整的版本：LLM + Emotion + Persona。
"""

from persona import Persona, PersonaSelector, PresetPersonas
from persona_emotion_detector import EmotionDetector
from persona_llm_client import LLMClient


class ChatBot:
    """人格感知 + 情感感知的智能聊天机器人。

    在 s03 基础上新增 PersonaSelector，实现"情绪影响人格，人格影响回复"的双层控制。

    Attributes:
        llm: LLM 客户端实例。
        emotion_detector: 情感检测器实例。
        persona_selector: 人格选择器实例。
        show_emotion: 是否在回复中展示情感标签。
        show_persona: 是否在回复中展示当前人格。
    """

    SELF_INTRO: str = (
        "我是 04EmotionBot，一个拥有多种人格的情感聊天机器人！\n"
        "目前我处于 s04 阶段，具备情感识别 + 人格系统。\n"
        "我能感知你的情绪，并切换不同的人格风格来回应你。"
    )

    # 人格 + 情感融合的 system prompt 模板
    SYSTEM_PROMPT_TEMPLATE: str = (
        "你当前的身份是：{persona_name}（{persona_style}）\n"
        "{persona_prompt}\n\n"
        "【用户当前情绪】{emotion_cn}\n"
        "{emotion_guide}\n\n"
        "请严格以上述人格的风格回应用户，同时考虑用户的情绪状态。"
    )

    def __init__(
        self,
        llm_mode: str = "mock",
        emotion_mode: str = "rule",
        auto_persona: bool = True,
        show_emotion: bool = True,
        show_persona: bool = True,
    ) -> None:
        """初始化人格聊天机器人。

        Args:
            llm_mode: LLM 运行模式，"mock" 或 "api"。
            emotion_mode: 情感检测模式，"rule" 或 "llm"。
            auto_persona: 是否自动根据情绪选择人格。
            show_emotion: 是否展示情感标签。
            show_persona: 是否展示当前人格。
        """
        self.llm: LLMClient = LLMClient(mode=llm_mode)
        self.emotion_detector: EmotionDetector = EmotionDetector(mode=emotion_mode)
        self.persona_selector: PersonaSelector = PersonaSelector(auto_select=auto_persona)
        self.show_emotion: bool = show_emotion
        self.show_persona: bool = show_persona

        if llm_mode == "api":
            self.llm.enable_api()

        if emotion_mode == "llm":
            self.emotion_detector.llm_client = self.llm

    # ── 核心方法 ──────────────────────────────────────────────

    def reply(self, text: str) -> str:
        """根据用户输入进行情感分析 + 人格选择，生成双重增强的回复。

        流程：
          1. EmotionDetector.detect(text) → emotion
          2. PersonaSelector.select(emotion, text) → persona
          3. 构建 persona + emotion 融合的 system_prompt
          4. LLMClient.chat(text, combined_prompt) → response

        Args:
            text: 用户输入的原始文本。

        Returns:
            str: LLM 以指定人格风格生成的情感感知回复。
        """
        cleaned: str = text.strip()
        if not cleaned:
            return "你什么都没说哦～输入点什么吧，我可是有多重人格的机器人呢！"

        # ── 步骤 1：情感检测 ──────────────────────────────────
        emotion: str = self.emotion_detector.detect(cleaned)

        # ── 步骤 2：人格选择 ──────────────────────────────────
        persona: Persona = self.persona_selector.select(emotion, cleaned)

        # ── 步骤 3：构建融合 prompt ────────────────────────────
        system_prompt: str = self._build_persona_emotion_prompt(persona, emotion)

        # ── 步骤 4：通过 LLM 获取回复 ─────────────────────────
        response: str = self.llm.chat(cleaned, system_prompt=system_prompt)

        # ── 可选：附加元信息标签 ──────────────────────────────
        prefix_parts: list[str] = []
        if self.show_persona:
            prefix_parts.append(f"人格：{persona.emoji} {persona.name}")
        if self.show_emotion and emotion != EmotionDetector.NEUTRAL:
            prefix_parts.append(f"情绪：{EmotionDetector.emotion_cn_name(emotion)}")

        if prefix_parts:
            response = f"[{' | '.join(prefix_parts)}]\n{response}"

        return response

    def switch_to_api(self) -> bool:
        """切换到 API 模式。"""
        return self.llm.enable_api()

    # ── 人格控制方法 ──────────────────────────────────────────

    def set_persona(self, persona_name: str) -> bool:
        """手动设置人格（自动选择将被关闭）。

        Args:
            persona_name: 人格名称。

        Returns:
            bool: 是否设置成功。
        """
        return self.persona_selector.set_persona(persona_name)

    def set_auto_persona(self) -> None:
        """切换到自动人格选择模式。"""
        self.persona_selector.set_auto()

    def list_personas(self) -> list[Persona]:
        """列出所有可用人格。"""
        return self.persona_selector.list_personas()

    @property
    def current_persona(self) -> Persona:
        """当前使用的人格"""
        return self.persona_selector.current_persona

    @property
    def current_llm_mode(self) -> str:
        """当前 LLM 模式"""
        return self.llm.mode

    @property
    def current_emotion_mode(self) -> str:
        """当前情感检测模式"""
        return self.emotion_detector.mode

    # ── 私有方法 ──────────────────────────────────────────────

    def _build_persona_emotion_prompt(self, persona: Persona, emotion: str) -> str:
        """构建融合了人格和情感上下文的 system prompt。

        Args:
            persona: 当前选中的人格。
            emotion: 检测到的情感标签。

        Returns:
            str: 融合后的 system prompt。
        """
        emotion_cn: str = EmotionDetector.emotion_cn_name(emotion)
        emotion_guide: str = EmotionDetector.emotion_reply_guide(emotion)
        return self.SYSTEM_PROMPT_TEMPLATE.format(
            persona_name=persona.name,
            persona_style=persona.style,
            persona_prompt=persona.prompt,
            emotion_cn=emotion_cn,
            emotion_guide=emotion_guide,
        )
