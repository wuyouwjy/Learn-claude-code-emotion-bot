"""
s01_cli_chatbot — ChatBot 类

实现基于规则的简单回复逻辑，不使用任何大模型 API。
支持的关键词匹配：你好、你是谁、再见，以及默认回复。
"""


class ChatBot:
    """极简规则聊天机器人。

    通过 if-elif 进行关键词匹配，返回预设回复。
    不依赖任何外部 API 或大模型。
    """

    # 机器人的自我介绍文本
    SELF_INTRO: str = (
        "我是 04EmotionBot，一个正在成长中的情感聊天机器人！\n"
        "目前我处于 s01 阶段，只能基于规则回复简单的关键词。\n"
        "未来我会逐步接入大模型、情感识别、人格系统和长期记忆。"
    )

    def reply(self, text: str) -> str:
        """根据用户输入的文本，返回对应的规则回复。

        Args:
            text: 用户输入的原始文本（首尾空格会被自动去除）。

        Returns:
            str: 机器人根据规则匹配后的回复内容。
        """
        # 预处理：去除首尾空白字符
        cleaned: str = text.strip()

        # 规则匹配（按优先级从高到低）
        if "你好" in cleaned or "hello" in cleaned.lower() or "hi" in cleaned.lower():
            return self._reply_greeting()

        elif "你是谁" in cleaned or "你是谁？" in cleaned or "who are you" in cleaned.lower():
            return self._reply_intro()

        elif "再见" in cleaned or "拜拜" in cleaned or "bye" in cleaned.lower():
            return self._reply_farewell()

        elif "谢谢" in cleaned or "thank" in cleaned.lower():
            return self._reply_thanks()

        else:
            return self._reply_default()

    # ── 各类回复方法 ──────────────────────────────────────────

    def _reply_greeting(self) -> str:
        """你好 → 友好问候回复"""
        return "你好呀，很高兴认识你！有什么我可以帮你的吗？"

    def _reply_intro(self) -> str:
        """你是谁 → 自我介绍回复"""
        return self.SELF_INTRO

    def _reply_farewell(self) -> str:
        """再见 → 告别回复"""
        return "再见！期待下次和你聊天，祝你今天开心！"

    def _reply_thanks(self) -> str:
        """谢谢 → 礼貌回复"""
        return "不客气！能帮到你我很开心~"

    def _reply_default(self) -> str:
        """默认回复 — 无法匹配任何规则时使用"""
        return (
            "不好意思，我还不太理解你说的话。\n"
            "目前我能识别的内容包括：'你好'、'你是谁'、'谢谢'、'再见'。\n"
            "试试看吧！"
        )
