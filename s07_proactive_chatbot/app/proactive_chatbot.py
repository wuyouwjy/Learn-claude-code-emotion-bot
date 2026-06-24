"""
s07_proactive_chatbot — ChatBot 类（主动陪伴增强版）

在 s06 的 Agent 基础上新增 ProactiveEngine：
  用户回复循环中嵌入主动检查点 →
  每次用户发言后，ProactiveEngine 判断是否需要主动追加关怀消息。

六层增强架构：Emotion → Persona → Memory → Agent → LLM → Proactive
"""

from typing import Optional

from proactive_agent import Agent
from proactive_emotion_detector import EmotionDetector
from proactive_engine import ProactiveEngine
from proactive_llm_client import LLMClient
from proactive_memory import Memory
from proactive_persona import Persona, PersonaSelector


class ChatBot:
    """主动陪伴 + Agent 增强的情感聊天机器人。

    六层架构：
      Emotion    → 感知用户情绪
      Persona    → 定义机器人人格
      Memory     → 记住用户信息
      Agent      → 决策是否调用工具
      LLM        → 生成回复
      Proactive  → 主动关怀（s07 新增）

    Attributes:
        proactive_engine: 主动陪伴引擎。
        proactive_mode: 是否启用主动模式。
    """

    SELF_INTRO: str = (
        "我是 04EmotionBot，一个具备主动陪伴能力的情感聊天机器人！\n"
        "目前我处于 s07 阶段：情感 + 人格 + 记忆 + Agent + 主动陪伴。\n"
        "我不只会等你说话——如果你情绪低落，我会主动关心你。"
    )

    SYSTEM_PROMPT_TEMPLATE: str = (
        "你当前的身份是：{persona_name}（{persona_style}）\n"
        "{persona_prompt}\n\n"
        "【用户当前情绪】{emotion_cn}\n"
        "{emotion_guide}\n\n"
        "【用户历史记忆】\n{memory_context}\n\n"
        "【最近对话】\n{short_term_context}\n\n"
        "请严格以上述人格的风格回应用户。\n{extra_context}"
    )

    def __init__(
        self,
        llm_mode: str = "mock",
        emotion_mode: str = "rule",
        auto_persona: bool = True,
        proactive_mode: bool = True,
        show_emotion: bool = True,
        show_persona: bool = True,
        show_memory: bool = False,
        show_agent: bool = True,
        show_proactive: bool = True,
        storage_path: str = "",
    ) -> None:
        self.llm = LLMClient(mode=llm_mode)
        self.emotion_detector = EmotionDetector(mode=emotion_mode)
        self.persona_selector = PersonaSelector(auto_select=auto_persona)
        self.memory = Memory(storage_path=storage_path or None)
        self.agent = Agent(llm=self.llm, memory=self.memory, show_tool_usage=show_agent)
        self.proactive_engine = ProactiveEngine(
            memory=self.memory,
            emotion_detector=self.emotion_detector,
            persona_selector=self.persona_selector,
            llm=self.llm,
            cooldown_seconds=120,
        )
        self.proactive_mode = proactive_mode
        self.show_emotion = show_emotion
        self.show_persona = show_persona
        self.show_memory = show_memory
        self.show_agent = show_agent
        self.show_proactive = show_proactive

        if llm_mode == "api": self.llm.enable_api()
        if emotion_mode == "llm": self.emotion_detector.llm_client = self.llm

    # ── 核心方法 ──────────────────────────────────────────────

    def reply(self, text: str) -> str:
        """生成回复，并在回复后检查是否需要主动关怀。

        流程：
          1-3. Emotion + Persona + Memory
          4. Agent 决策 → 工具 or LLM
          5. LLM 生成回复 → 记忆更新
          6. ProactiveEngine 检查 → 可选主动消息
        """
        cleaned = text.strip()
        if not cleaned:
            return "你什么都没说哦～不过我一直在这儿陪着你呢。"

        # ── 感知层 ──────────────────────────────────────────
        emotion = self.emotion_detector.detect(cleaned)
        persona = self.persona_selector.select(emotion, cleaned)
        memory_context = self.memory.retrieve_relevant_memory(cleaned)
        short_term_context = self.memory.get_short_term_context(limit=6)

        # ── Agent 决策 ───────────────────────────────────────
        agent_result = self.agent.process(cleaned)
        decision = agent_result["decision"]

        # ── 生成回复 ─────────────────────────────────────────
        if decision.startswith("tool:"):
            tool_name = agent_result["tool_name"]
            extra = f"【工具调用结果】（{tool_name}）\n{agent_result['tool_result']}\n\n请将结果自然地融入回复。"
            system_prompt = self._build_full_prompt(persona, emotion, memory_context, short_term_context, extra)
            raw = self.llm.chat(cleaned, system_prompt=system_prompt)
            if self.show_agent:
                raw = f"[🔧 Agent: {tool_name}]\n{raw}"
        else:
            extra = "（直接对话）"
            system_prompt = self._build_full_prompt(persona, emotion, memory_context, short_term_context, extra)
            raw = self.llm.chat(cleaned, system_prompt=system_prompt)

        # ── 记忆更新 ─────────────────────────────────────────
        self.memory.add_short_term("user", cleaned)
        self.memory.add_short_term("assistant", raw[:200])
        self.memory.update_memory(cleaned, emotion)

        # ── 元信息标签 ───────────────────────────────────────
        prefix = []
        if self.show_persona: prefix.append(f"人格：{persona.emoji} {persona.name}")
        if self.show_emotion and emotion != EmotionDetector.NEUTRAL:
            prefix.append(f"情绪：{EmotionDetector.emotion_cn_name(emotion)}")
        if self.show_memory and "暂无" not in memory_context: prefix.append("记忆已加载")
        if prefix: raw = f"[{' | '.join(prefix)}]\n{raw}"

        # ── 主动关怀检查（s07 新增）──────────────────────────
        if self.proactive_mode and self.proactive_engine.should_proactive_talk():
            proactive_msg = self.proactive_engine.generate_proactive_message()
            if self.show_proactive:
                raw += f"\n\n💬 [主动关怀 · {self.proactive_engine.trigger_reason}]\n{proactive_msg}"
            else:
                raw += f"\n\n{proactive_msg}"

        return raw

    # ── 辅助方法：无需用户输入时获取主动消息 ──────────────────

    def get_proactive_message(self) -> Optional[str]:
        """供主循环在空闲时调用，获取主动消息。

        Returns:
            Optional[str]: 主动消息文本，不需要时为 None。
        """
        if not self.proactive_mode: return None
        if self.proactive_engine.should_proactive_talk():
            return self.proactive_engine.generate_proactive_message()
        return None

    # ── 控制方法 ──────────────────────────────────────────────

    def switch_to_api(self) -> bool: return self.llm.enable_api()
    def set_persona(self, name): return self.persona_selector.set_persona(name)
    def set_auto_persona(self): self.persona_selector.set_auto()
    def list_personas(self): return self.persona_selector.list_personas()
    def list_tools(self): return self.agent.list_tools()
    def clear_memory(self): self.memory.clear()
    def get_memory_summary(self): return self.memory.summary()
    def get_emotion_trend(self): return self.proactive_engine.analyze_emotion_trend()

    @property
    def current_persona(self): return self.persona_selector.current_persona
    @property
    def current_llm_mode(self): return self.llm.mode
    @property
    def current_emotion_mode(self): return self.emotion_detector.mode

    def _build_full_prompt(self, persona, emotion, mem_ctx, short_ctx, extra):
        return self.SYSTEM_PROMPT_TEMPLATE.format(
            persona_name=persona.name, persona_style=persona.style, persona_prompt=persona.prompt,
            emotion_cn=EmotionDetector.emotion_cn_name(emotion),
            emotion_guide=EmotionDetector.emotion_reply_guide(emotion),
            memory_context=mem_ctx, short_term_context=short_ctx, extra_context=extra,
        )
