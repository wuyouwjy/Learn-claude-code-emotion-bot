"""
s02_llm_chatbot — ChatBot 类（LLM 升级版）

从 s01 的 if-elif 规则匹配升级为 LLM 驱动。
对外接口与 s01 保持一致（reply 方法签名相同），
内部逻辑从规则引擎替换为 LLMClient 调用。
"""

from llm_client import LLMClient


class ChatBot:
    """基于大模型的智能聊天机器人。

    与 s01 的 ChatBot 保持相同接口（reply 方法），
    但内部通过 LLMClient 生成回复，不再使用硬编码规则。

    Attributes:
        llm: LLMClient 实例，管理大模型调用。
    """

    # 机器人的自我介绍文本（保留常量，供外部引用）
    SELF_INTRO: str = (
        "我是 04EmotionBot，一个正在成长中的情感聊天机器人！\n"
        "目前我处于 s02 阶段，已接入 DeepSeek 大模型，可以进行自由对话。\n"
        "未来我还会逐步获得情感识别、人格系统和长期记忆的能力。"
    )

    def __init__(self, mode: str = "mock") -> None:
        """初始化聊天机器人。

        Args:
            mode: LLM 运行模式，"mock"（默认）或 "api"。
        """
        self.llm: LLMClient = LLMClient(mode=mode)

        # 如果是 api 模式，在初始化时完成 SDK 导入和客户端创建
        if mode == "api":
            self.llm.enable_api()

    def reply(self, text: str) -> str:
        """根据用户输入的文本，通过 LLM 生成回复。

        Args:
            text: 用户输入的原始文本。

        Returns:
            str: LLM 生成的回复内容。
        """
        # 预处理：去除首尾空白
        cleaned: str = text.strip()

        # 空输入直接返回提示
        if not cleaned:
            return "你什么都没说哦～试试输入点什么吧！"

        # 通过 LLM 客户端获取回复
        return self.llm.chat(cleaned)

    def switch_to_api(self) -> bool:
        """尝试从 mock 模式切换到 API 模式。

        Returns:
            bool: 切换是否成功。
        """
        return self.llm.enable_api()

    @property
    def current_mode(self) -> str:
        """当前运行模式"""
        return self.llm.mode
