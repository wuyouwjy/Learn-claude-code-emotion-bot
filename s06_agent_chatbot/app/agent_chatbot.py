"""
s06_agent_chatbot — ChatBot 类（Agent 增强版）

在 s05 的 Emotion + Persona + Memory 基础上新增 Agent 层：
  1. 情感检测 → 2. 人格选择 → 3. 记忆检索
  4. Agent 决策（工具调用 or 直接 LLM）
  5. LLM 生成/润色回复 → 6. 记忆更新

五层增强架构：Emotion → Persona → Memory → Agent → LLM
"""

from agent_core import Agent
from agent_emotion_detector import EmotionDetector
from agent_llm_client import LLMClient
from agent_memory import Memory
from agent_persona import Persona, PersonaSelector


class ChatBot:
    """Agent 增强的情感聊天机器人。

    五层架构：
      Emotion → 感知用户情绪
      Persona  → 定义机器人人格
      Memory   → 记住用户信息
      Agent    → 决策是否调用工具（s06 新增）
      LLM      → 融合所有信息生成回复

    Attributes:
        llm: LLM 客户端。
        emotion_detector: 情感检测器。
        persona_selector: 人格选择器。
        memory: 记忆管理器。
        agent: Agent 控制器。
        show_*: 各类标签开关。
    """

    SELF_INTRO: str = (
        "我是 04EmotionBot，一个具备 Agent 能力的情感聊天机器人！\n"
        "目前我处于 s06 阶段：情感识别 + 人格系统 + 长期记忆 + Agent 工具调用。\n"
        "我可以计算、搜索知识，还能记住关于你的重要信息。"
    )

    # 五层融合 system prompt 模板
    SYSTEM_PROMPT_TEMPLATE: str = (
        "你当前的身份是：{persona_name}（{persona_style}）\n"
        "{persona_prompt}\n\n"
        "【用户当前情绪】{emotion_cn}\n"
        "{emotion_guide}\n\n"
        "【用户历史记忆】\n"
        "{memory_context}\n\n"
        "【最近对话】\n"
        "{short_term_context}\n\n"
        "请严格以上述人格的风格回应用户。\n"
        "{extra_context}"
    )

    def __init__(
        self,
        llm_mode: str = "mock",
        emotion_mode: str = "rule",
        auto_persona: bool = True,
        show_emotion: bool = True,
        show_persona: bool = True,
        show_memory: bool = False,
        show_agent: bool = True,
        storage_path: str = "",
    ) -> None:
        """初始化 Agent 增强聊天机器人。"""
        self.llm = LLMClient(mode=llm_mode)
        self.emotion_detector = EmotionDetector(mode=emotion_mode)
        self.persona_selector = PersonaSelector(auto_select=auto_persona)
        self.memory = Memory(storage_path=storage_path or None)
        self.agent = Agent(llm=self.llm, memory=self.memory, show_tool_usage=show_agent)
        self.show_emotion = show_emotion
        self.show_persona = show_persona
        self.show_memory = show_memory
        self.show_agent = show_agent

        if llm_mode == "api":
            self.llm.enable_api()
        if emotion_mode == "llm":
            self.emotion_detector.llm_client = self.llm

    # ── 核心方法 ──────────────────────────────────────────────

    def reply(self, text: str) -> str:
        """生成 Agent 增强 + 记忆 + 人格 + 情感感知的回复。

        完整流程（6 步）：
          1. 情感检测 → 2. 人格选择 → 3. 记忆检索
          4. Agent 决策（工具 or LLM）→ 5. LLM 生成 → 6. 记忆更新

        Args:
            text: 用户输入文本。

        Returns:
            str: Agent 处理后的回复。
        """
        cleaned = text.strip()
        if not cleaned:
            return "你什么都没说哦～不过我可以帮你计算、搜索或回忆之前的事情！"

        # ── 步骤 1-3：感知层（Emotion + Persona + Memory）─────
        emotion = self.emotion_detector.detect(cleaned)
        persona = self.persona_selector.select(emotion, cleaned)
        memory_context = self.memory.retrieve_relevant_memory(cleaned)
        short_term_context = self.memory.get_short_term_context(limit=6)

        # ── 步骤 4：Agent 决策 ────────────────────────────────
        agent_result = self.agent.process(cleaned)
        decision = agent_result["decision"]

        # ── 步骤 5：生成回复 ──────────────────────────────────
        if decision.startswith("tool:"):
            tool_name = agent_result["tool_name"]
            tool_result = agent_result["tool_result"]
            # 用工具结果增强 prompt
            extra_context = (
                f"【工具调用结果】（来自 {tool_name} 工具）\n"
                f"{tool_result}\n\n"
                f"请将以上工具结果自然地融入回复中，用人格风格表达。"
            )
            system_prompt = self._build_full_prompt(
                persona, emotion, memory_context, short_term_context, extra_context
            )
            raw_response = self.llm.chat(cleaned, system_prompt=system_prompt)
            # 添加工具调用前缀
            if self.show_agent:
                raw_response = f"[🔧 Agent 调用: {tool_name}]\n{raw_response}"
        else:
            extra_context = "（本次未使用工具，直接对话即可。）"
            system_prompt = self._build_full_prompt(
                persona, emotion, memory_context, short_term_context, extra_context
            )
            raw_response = self.llm.chat(cleaned, system_prompt=system_prompt)

        # ── 步骤 6：记忆更新 ──────────────────────────────────
        self.memory.add_short_term("user", cleaned)
        self.memory.add_short_term("assistant", raw_response[:200])
        self.memory.update_memory(cleaned, emotion)

        # ── 附加元信息标签 ─────────────────────────────────────
        prefix_parts = []
        if self.show_persona:
            prefix_parts.append(f"人格：{persona.emoji} {persona.name}")
        if self.show_emotion and emotion != EmotionDetector.NEUTRAL:
            prefix_parts.append(f"情绪：{EmotionDetector.emotion_cn_name(emotion)}")
        if self.show_memory and "暂无" not in memory_context:
            prefix_parts.append("记忆已加载")

        if prefix_parts:
            raw_response = f"[{' | '.join(prefix_parts)}]\n{raw_response}"

        return raw_response

    # ── 控制方法 ──────────────────────────────────────────────

    def switch_to_api(self) -> bool:
        return self.llm.enable_api()

    def set_persona(self, name: str) -> bool:
        return self.persona_selector.set_persona(name)

    def set_auto_persona(self) -> None:
        self.persona_selector.set_auto()

    def list_personas(self) -> list[Persona]:
        return self.persona_selector.list_personas()

    def list_tools(self) -> list[dict[str, str]]:
        return self.agent.list_tools()

    def clear_memory(self) -> None:
        self.memory.clear()

    def get_memory_summary(self) -> str:
        return self.memory.summary()

    @property
    def current_persona(self) -> Persona:
        return self.persona_selector.current_persona

    @property
    def current_llm_mode(self) -> str:
        return self.llm.mode

    @property
    def current_emotion_mode(self) -> str:
        return self.emotion_detector.mode

    # ── 私有方法 ──────────────────────────────────────────────

    def _build_full_prompt(self, persona, emotion, memory_ctx, short_ctx, extra) -> str:
        return self.SYSTEM_PROMPT_TEMPLATE.format(
            persona_name=persona.name,
            persona_style=persona.style,
            persona_prompt=persona.prompt,
            emotion_cn=EmotionDetector.emotion_cn_name(emotion),
            emotion_guide=EmotionDetector.emotion_reply_guide(emotion),
            memory_context=memory_ctx,
            short_term_context=short_ctx,
            extra_context=extra,
        )
