"""
s09_planner_agent — ChatBot 类（规划增强版）

在 s08 多模态情感机器人的基础上，新增自主任务规划能力：
  - chat_text()           : 普通文本对话（兼容 s08）
  - chat_with_plan()      : 规划式对话（自动拆解任务并执行）
  - plan_only()           : 仅生成计划（不执行）
  - execute_task()        : 执行已有任务

核心升级：
  s08 → 被动响应          （Reactive Agent）
  s09 → 自主规划+执行     （Planning Agent）
"""

from __future__ import annotations

from typing import Any, Optional

from agent import PlanningAgent
from emotion_detector import EmotionDetector
from llm_client import LLMClient
from memory import Memory
from multimodal_manager import MultimodalManager
from persona import Persona, PersonaSelector


class ChatBot:
    """规划情感聊天机器人（s09）。

    集成所有 s08 能力 + 新增的规划引擎：
      - Emotion + Persona + Memory + LLM + Multimodal（继承 s08）
      - Planner + TaskManager + WorkflowEngine + PlanningAgent（s09 新增）

    两种对话模式：
      1. 普通模式（chat_text）：直接回复，适合日常聊天
      2. 规划模式（chat_with_plan）：自动拆解任务并执行计划

    Attributes:
        agent: 规划智能体（核心新增）。
        llm: LLM 客户端。
        emotion_detector: 情绪检测器。
        persona_selector: 人格选择器。
        memory: 记忆系统。
        multimodal: 多模态管理器。
    """

    SELF_INTRO: str = (
        "我是 04EmotionBot，一个具备自主规划能力的情感聊天机器人！\n"
        "目前我处于 s09 阶段：在 s08 多模态能力的基础上，\n"
        "新增了任务拆解、计划生成、工作流执行和动态修订能力。\n"
        "你可以对我说「帮我制定...」「帮我总结...」「帮我分析...」来体验规划功能！"
    )

    def __init__(
        self,
        llm_mode: str = "mock",
        emotion_mode: str = "rule",
        auto_persona: bool = True,
        storage_path: str = "",
        max_revisions: int = 3,
    ) -> None:
        """初始化聊天机器人。

        Args:
            llm_mode: LLM 模式（"mock" 或 "api"）。
            emotion_mode: 情绪检测模式（"rule" 或 "llm"）。
            auto_persona: 是否自动选择人格。
            storage_path: 记忆存储路径。
            max_revisions: 计划最大修订次数。
        """
        # 基础模块
        self.llm = LLMClient(mode=llm_mode)
        self.emotion_detector = EmotionDetector(mode=emotion_mode)
        self.persona_selector = PersonaSelector(auto_select=auto_persona)
        self.memory = Memory(storage_path=storage_path or None)
        self.multimodal = MultimodalManager()

        # ── s09 核心：规划智能体 ──
        self.agent = PlanningAgent(
            memory=self.memory,
            llm_client=self.llm,
            emotion_detector=self.emotion_detector,
            persona_selector=self.persona_selector,
            max_revisions=max_revisions,
        )

        # 显示控制
        self.show_emotion: bool = True
        self.show_persona: bool = True

        # 初始化（API 模式）
        if llm_mode == "api":
            self.llm.enable_api()
        if emotion_mode == "llm":
            self.emotion_detector.llm_client = self.llm

    # ── 对话接口 ──────────────────────────────────────────────────

    def chat_text(self, text: str) -> dict[str, Any]:
        """普通文本对话（兼容 s08）。

        适合日常聊天，不触发规划引擎。

        Args:
            text: 用户文本。

        Returns:
            dict: {text_response, emotion, persona_name, modality}
        """
        result = self.multimodal.process_text(
            text=text,
            emotion_detector=self.emotion_detector,
            persona_selector=self.persona_selector,
            memory=self.memory,
            llm=self.llm,
            persona_name=self.current_persona.name,
        )
        return result

    def chat_with_plan(
        self, text: str, auto_execute: bool = True
    ) -> dict[str, Any]:
        """规划式对话：自动拆解任务并执行。

        适合复杂任务（如"帮我制定学习计划"、"总结某领域发展"）。

        Args:
            text: 用户任务描述。
            auto_execute: 是否自动执行计划。

        Returns:
            dict: 包含 plan、results、summary 等完整信息。
        """
        # 情绪检测
        emotion = self.emotion_detector.detect(text)

        # 构建上下文
        context = {
            "emotion": emotion,
            "user_profile": self.memory.long_term.get("user_profile", {}),
        }

        # 通过 PlanningAgent 执行
        result = self.agent.run(text, context=context, auto_execute=auto_execute)

        # 更新记忆
        self.memory.add_short_term("user", text)
        self.memory.add_short_term("assistant", result.get("summary", "")[:200])
        self.memory.update_memory(text, emotion)

        # 记录规划历史
        self.memory.add_plan_record(
            task=text,
            status="completed" if result.get("completed") else "partial",
            plan_version=result.get("plan_version", 1),
            steps_count=result.get("plan", {}).get("steps", []).__len__(),
        )

        return result

    def plan_only(self, text: str) -> dict[str, Any]:
        """仅生成计划，不执行。

        Args:
            text: 用户任务描述。

        Returns:
            dict: 包含计划信息。
        """
        return self.agent.plan_only(text)

    def reply(self, text: str) -> str:
        """文本快捷回复（兼容旧接口）。

        自动判断是否需要规划模式：
          - 包含规划关键词 → 规划模式
          - 否则 → 普通文本对话
        """
        # 规划触发关键词
        plan_keywords = [
            "制定", "计划", "规划", "总结", "调研", "分析",
            "帮我做", "帮我写", "帮我整理", "帮我比较", "帮我制定",
            "学习路线", "学习路径", "怎么做", "如何", "方案",
        ]

        if any(kw in text for kw in plan_keywords):
            result = self.chat_with_plan(text)
            return result.get("summary", result.get("text_response", ""))

        result = self.chat_text(text)
        return result["text_response"]

    # ── 任务管理接口 ──────────────────────────────────────────────

    def execute_task(self, task_id: str) -> dict[str, Any]:
        """执行已有任务。

        Args:
            task_id: 任务 ID。

        Returns:
            dict: 执行结果。
        """
        return self.agent.execute_task(task_id)

    def get_task_progress(self) -> str:
        """获取当前任务进度。"""
        return self.agent.get_task_progress()

    def get_task_stats(self) -> dict[str, int]:
        """获取任务统计。"""
        return self.agent.get_stats()

    def list_task_history(self) -> list[dict[str, Any]]:
        """获取任务执行历史。"""
        return self.agent.list_history()

    # ── 控制方法（兼容 s08 接口）─────────────────────────────────

    def switch_to_api(self) -> bool:
        """切换到 API 模式。"""
        return self.llm.enable_api()

    def set_persona(self, name: str) -> bool:
        """手动设置人格。"""
        return self.persona_selector.set_persona(name)

    def set_auto_persona(self) -> None:
        """切换为自动人格选择。"""
        self.persona_selector.set_auto()

    def list_personas(self) -> list[Persona]:
        """列出所有可用人格。"""
        return self.persona_selector.list_personas()

    def clear_memory(self) -> None:
        """清空所有记忆。"""
        self.memory.clear()

    def get_memory_summary(self) -> str:
        """获取记忆摘要。"""
        return self.memory.summary()

    def get_stats(self) -> dict[str, Any]:
        """获取综合统计信息。"""
        return {
            "multimodal": self.multimodal.stats,
            "tasks": self.agent.get_stats(),
            "persona": self.current_persona.name,
            "llm_mode": self.llm.mode,
        }

    # ── 属性 ──────────────────────────────────────────────────────

    @property
    def current_persona(self) -> Persona:
        return self.persona_selector.current_persona

    @property
    def current_llm_mode(self) -> str:
        return self.llm.mode
