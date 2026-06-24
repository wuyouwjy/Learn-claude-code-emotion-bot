"""
s05_memory_chatbot — ChatBot 类（记忆增强版）

在 s04 的 Emotion + Persona 基础上新增 Memory 层：
  1. 用户输入 → EmotionDetector 检测情感
  2. PersonaSelector 根据情绪选择人格
  3. Memory.retrieve_relevant_memory() 检索相关记忆
  4. 构建 persona + emotion + memory 融合的 system prompt
  5. LLMClient 生成回复
  6. Memory.update_memory() 更新记忆
  7. Memory.add_short_term() 记录对话

这是当前 04EmotionBot 最完整的版本：LLM + Emotion + Persona + Memory。
"""

from memory import Memory
from memory_emotion_detector import EmotionDetector
from memory_llm_client import LLMClient
from memory_persona import Persona, PersonaSelector


class ChatBot:
    """记忆增强 + 人格感知 + 情感感知的智能聊天机器人。

    四层增强架构：
      Emotion  → 感知用户"现在怎么了"
      Persona  → 定义机器人"我是谁"
      Memory   → 记住用户"之前说过什么"
      LLM      → 融合以上三层生成回复

    Attributes:
        llm: LLM 客户端。
        emotion_detector: 情感检测器。
        persona_selector: 人格选择器。
        memory: 记忆管理器。
        show_emotion: 是否展示情感标签。
        show_persona: 是否展示人格标签。
        show_memory: 是否展示记忆状态。
    """

    SELF_INTRO: str = (
        "我是 04EmotionBot，一个拥有记忆能力的情感聊天机器人！\n"
        "目前我处于 s05 阶段，具备情感识别 + 人格系统 + 长期记忆。\n"
        "我能记住你的偏好和重要信息，让每次对话都更加贴心。"
    )

    # 四层融合的 system prompt 模板
    SYSTEM_PROMPT_TEMPLATE: str = (
        "你当前的身份是：{persona_name}（{persona_style}）\n"
        "{persona_prompt}\n\n"
        "【用户当前情绪】{emotion_cn}\n"
        "{emotion_guide}\n\n"
        "【用户历史记忆】\n"
        "{memory_context}\n\n"
        "【最近对话】\n"
        "{short_term_context}\n\n"
        "请严格以上述人格的风格回应用户。在回复中：\n"
        "  1. 体现对用户情绪的理解和回应\n"
        "  2. 如果记忆中有相关信息，自然地融入对话中\n"
        "  3. 保持人格一致的说话风格"
    )

    def __init__(
        self,
        llm_mode: str = "mock",
        emotion_mode: str = "rule",
        auto_persona: bool = True,
        show_emotion: bool = True,
        show_persona: bool = True,
        show_memory: bool = False,
        storage_path: str = "",
    ) -> None:
        """初始化记忆增强聊天机器人。

        Args:
            llm_mode: LLM 运行模式。
            emotion_mode: 情感检测模式。
            auto_persona: 是否自动选择人格。
            show_emotion: 展示情感标签。
            show_persona: 展示人格标签。
            show_memory: 展示记忆状态（调试用）。
            storage_path: 记忆存储路径，空字符串使用默认路径。
        """
        self.llm: LLMClient = LLMClient(mode=llm_mode)
        self.emotion_detector: EmotionDetector = EmotionDetector(mode=emotion_mode)
        self.persona_selector: PersonaSelector = PersonaSelector(auto_select=auto_persona)
        self.memory: Memory = Memory(storage_path=storage_path or None)
        self.show_emotion: bool = show_emotion
        self.show_persona: bool = show_persona
        self.show_memory: bool = show_memory

        if llm_mode == "api":
            self.llm.enable_api()
        if emotion_mode == "llm":
            self.emotion_detector.llm_client = self.llm

    # ── 核心方法 ──────────────────────────────────────────────

    def reply(self, text: str) -> str:
        """生成记忆增强 + 人格感知 + 情感感知的回复。

        完整流程（5 步）：
          1. 情感检测
          2. 人格选择
          3. 记忆检索
          4. LLM 生成（含记忆上下文）
          5. 记忆更新

        Args:
            text: 用户输入文本。

        Returns:
            str: 融合了情感、人格、记忆上下文的回复。
        """
        cleaned: str = text.strip()
        if not cleaned:
            return "你什么都没说哦～但我还记得我们之前的对话呢，想说点什么吗？"

        # ── 步骤 1：情感检测 ──────────────────────────────────
        emotion: str = self.emotion_detector.detect(cleaned)

        # ── 步骤 2：人格选择 ──────────────────────────────────
        persona: Persona = self.persona_selector.select(emotion, cleaned)

        # ── 步骤 3：记忆检索 ──────────────────────────────────
        memory_context: str = self.memory.retrieve_relevant_memory(cleaned)
        short_term_context: str = self.memory.get_short_term_context(limit=6)

        # ── 步骤 4：构建融合 prompt → LLM 生成回复 ────────────
        system_prompt: str = self._build_full_prompt(
            persona, emotion, memory_context, short_term_context
        )
        response: str = self.llm.chat(cleaned, system_prompt=system_prompt)

        # ── 步骤 5：记忆更新 ──────────────────────────────────
        self.memory.add_short_term("user", cleaned)
        self.memory.add_short_term("assistant", response[:200])  # 截断存储
        self.memory.update_memory(cleaned, emotion)

        # ── 附加元信息标签 ─────────────────────────────────────
        prefix_parts: list[str] = []
        if self.show_persona:
            prefix_parts.append(f"人格：{persona.emoji} {persona.name}")
        if self.show_emotion and emotion != EmotionDetector.NEUTRAL:
            prefix_parts.append(f"情绪：{EmotionDetector.emotion_cn_name(emotion)}")
        if self.show_memory and "暂无" not in memory_context:
            prefix_parts.append("记忆：已加载")

        if prefix_parts:
            response = f"[{' | '.join(prefix_parts)}]\n{response}"

        return response

    def switch_to_api(self) -> bool:
        """切换到 API 模式。"""
        return self.llm.enable_api()

    # ── 人格控制 ──────────────────────────────────────────────

    def set_persona(self, persona_name: str) -> bool:
        return self.persona_selector.set_persona(persona_name)

    def set_auto_persona(self) -> None:
        self.persona_selector.set_auto()

    def list_personas(self) -> list[Persona]:
        return self.persona_selector.list_personas()

    @property
    def current_persona(self) -> Persona:
        return self.persona_selector.current_persona

    @property
    def current_llm_mode(self) -> str:
        return self.llm.mode

    @property
    def current_emotion_mode(self) -> str:
        return self.emotion_detector.mode

    # ── 记忆控制 ──────────────────────────────────────────────

    def clear_memory(self) -> None:
        """清空所有记忆。"""
        self.memory.clear()

    def get_memory_summary(self) -> str:
        """获取记忆摘要。"""
        return self.memory.summary()

    # ── 私有方法 ──────────────────────────────────────────────

    def _build_full_prompt(
        self,
        persona: Persona,
        emotion: str,
        memory_context: str,
        short_term_context: str,
    ) -> str:
        """构建融合了人格、情感、记忆、对话历史的完整 system prompt。

        Args:
            persona: 当前人格。
            emotion: 情感标签。
            memory_context: 长期记忆上下文。
            short_term_context: 短期对话历史。

        Returns:
            str: 四层融合的 system prompt。
        """
        return self.SYSTEM_PROMPT_TEMPLATE.format(
            persona_name=persona.name,
            persona_style=persona.style,
            persona_prompt=persona.prompt,
            emotion_cn=EmotionDetector.emotion_cn_name(emotion),
            emotion_guide=EmotionDetector.emotion_reply_guide(emotion),
            memory_context=memory_context,
            short_term_context=short_term_context,
        )
