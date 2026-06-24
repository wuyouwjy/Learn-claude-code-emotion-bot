"""
s03_emotion_chatbot — ChatBot 类（情感增强版）

在 s02 的 LLM 对话基础上新增情感识别层：
  1. 用户输入 → EmotionDetector 检测情感
  2. 构建情感感知的 system prompt
  3. LLMClient 根据情感上下文生成回复

对外接口与 s01/s02 保持一致（reply 方法签名相同）。
"""

from typing import Optional

from emotion_detector import EmotionDetector
from emotion_llm_client import LLMClient


class ChatBot:
    """情感感知的智能聊天机器人。

    与 s01/s02 的 ChatBot 保持相同接口（reply 方法），
    内部新增 EmotionDetector 进行情感分析，
    并将情感上下文注入 LLM 的 system prompt 中以调整回复风格。

    Attributes:
        emotion_detector: 情感检测器实例。
        llm: LLM 客户端实例。
        show_emotion: 是否在回复前展示检测到的情感。
    """

    # 机器人的自我介绍文本
    SELF_INTRO: str = (
        "我是 04EmotionBot，一个正在成长中的情感聊天机器人！\n"
        "目前我处于 s03 阶段，已具备情感识别能力。\n"
        "我能感知你的情绪，并以更贴心的方式回应你。"
    )

    # 情感感知的 system prompt 模板
    SYSTEM_PROMPT_TEMPLATE: str = (
        "你是一个名叫 04EmotionBot 的情感聊天机器人。\n"
        "你友善、热情，喜欢用中文与人交流。\n"
        "回答简洁明了，控制在 3-5 句话以内。\n\n"
        "【重要】用户当前的情绪状态是：{emotion_cn}\n"
        "{emotion_guide}\n\n"
        "请根据用户的情绪状态，调整你的回复语气和内容，让用户感到被理解和关心。"
    )

    def __init__(
        self,
        llm_mode: str = "mock",
        emotion_mode: str = "rule",
        show_emotion: bool = True,
    ) -> None:
        """初始化情感聊天机器人。

        Args:
            llm_mode: LLM 运行模式，"mock"（默认）或 "api"。
            emotion_mode: 情感检测模式，"rule"（默认）或 "llm"。
            show_emotion: 是否在回复中展示检测到的情感标签。
        """
        self.llm: LLMClient = LLMClient(mode=llm_mode)
        self.emotion_detector: EmotionDetector = EmotionDetector(mode=emotion_mode)
        self.show_emotion: bool = show_emotion

        # 如果是 api 模式，在初始化时完成 SDK 导入和客户端创建
        if llm_mode == "api":
            self.llm.enable_api()

        # 如果情感检测也是 llm 模式，绑定 llm_client 引用
        if emotion_mode == "llm":
            self.emotion_detector.llm_client = self.llm

    def reply(self, text: str) -> str:
        """根据用户输入进行情感分析，并生成情感感知的回复。

        流程：
          1. EmotionDetector.detect(text) → emotion
          2. 构建包含情感上下文的 system_prompt
          3. LLMClient.chat(text, system_prompt) → response

        Args:
            text: 用户输入的原始文本。

        Returns:
            str: LLM 生成的情感感知回复。
        """
        # 预处理
        cleaned: str = text.strip()

        # 空输入直接返回提示
        if not cleaned:
            return "你什么都没说哦～试试输入点什么吧，我很想知道你现在的心情！"

        # ── 步骤 1：情感检测 ──────────────────────────────────
        emotion: str = self.emotion_detector.detect(cleaned)

        # ── 步骤 2：构建情感感知的 system prompt ──────────────
        system_prompt: str = self._build_emotion_prompt(emotion)

        # ── 步骤 3：通过 LLM 获取回复 ─────────────────────────
        response: str = self.llm.chat(cleaned, system_prompt=system_prompt)

        # ── 可选：在回复中展示情感标签 ────────────────────────
        if self.show_emotion and emotion != EmotionDetector.NEUTRAL:
            emotion_label: str = EmotionDetector.emotion_cn_name(emotion)
            # 将情感标注以不可见方式附加（不影响用户体验）
            response = f"[感知情绪：{emotion_label}]\n{response}"

        return response

    def switch_to_api(self) -> bool:
        """尝试从 mock 模式切换到 API 模式。

        Returns:
            bool: 切换是否成功。
        """
        return self.llm.enable_api()

    @property
    def current_llm_mode(self) -> str:
        """当前 LLM 运行模式"""
        return self.llm.mode

    @property
    def current_emotion_mode(self) -> str:
        """当前情感检测模式"""
        return self.emotion_detector.mode

    # ── 私有方法 ──────────────────────────────────────────────

    def _build_emotion_prompt(self, emotion: str) -> str:
        """根据检测到的情感构建增强版 system prompt。

        Args:
            emotion: 情感标签（happy/sad/angry/anxious/neutral/excited/lonely）。

        Returns:
            str: 注入了情感上下文的系统提示词。
        """
        emotion_cn: str = EmotionDetector.emotion_cn_name(emotion)
        emotion_guide: str = EmotionDetector.emotion_reply_guide(emotion)
        return self.SYSTEM_PROMPT_TEMPLATE.format(
            emotion_cn=emotion_cn,
            emotion_guide=emotion_guide,
        )
