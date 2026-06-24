"""
s02_llm_chatbot — LLMClient 模块

封装大模型 API 调用，支持两种运行模式：
  1. mock 模式（默认）：模拟 LLM 返回，无需网络和 API Key
  2. api  模式：通过 DeepSeek Anthropic 兼容接口调用真实大模型

环境变量配置（api 模式需要）：
  - ANTHROPIC_AUTH_TOKEN   : API 密钥
  - ANTHROPIC_BASE_URL     : API 地址（默认 https://api.deepseek.com/anthropic）
  - ANTHROPIC_MODEL        : 模型名（默认 deepseek-v4-pro）
"""

import os
from typing import Optional


class LLMClient:
    """大模型客户端。

    封装了对 DeepSeek（Anthropic 兼容接口）的调用逻辑。
    默认使用 mock 模式，通过 enable_api() 切换到真实 API。
    """

    # ── 默认配置 ──────────────────────────────────────────────
    DEFAULT_BASE_URL: str = "https://api.deepseek.com/anthropic"
    DEFAULT_MODEL: str = "deepseek-v4-pro"
    DEFAULT_MAX_TOKENS: int = 1024

    def __init__(
        self,
        mode: str = "mock",
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        max_tokens: int = DEFAULT_MAX_TOKENS,
    ) -> None:
        """初始化 LLM 客户端。

        Args:
            mode: 运行模式，"mock" 或 "api"。
            base_url: API 地址，默认从环境变量 ANTHROPIC_BASE_URL 读取。
            model: 模型名称，默认从环境变量 ANTHROPIC_MODEL 读取。
            max_tokens: 最大生成 token 数。
        """
        self.mode: str = mode
        self.max_tokens: int = max_tokens

        # API 配置：优先使用传入参数，其次环境变量，最后默认值
        self.base_url: str = (
            base_url
            or os.getenv("ANTHROPIC_BASE_URL")
            or self.DEFAULT_BASE_URL
        )
        self.model: str = (
            model
            or os.getenv("ANTHROPIC_MODEL")
            or self.DEFAULT_MODEL
        )
        self.api_key: Optional[str] = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN")

        # 延迟初始化：只有在 api 模式下才导入 anthropic SDK
        self._client: Optional[object] = None

    # ── 公共方法 ──────────────────────────────────────────────

    def chat(self, message: str) -> str:
        """发送消息并获取 LLM 回复。

        Args:
            message: 用户输入的文本。

        Returns:
            str: LLM 返回的回复内容。
        """
        if self.mode == "api":
            return self._chat_api(message)
        else:
            return self._chat_mock(message)

    def enable_api(self) -> bool:
        """尝试切换到 API 模式。

        Returns:
            bool: True 表示切换成功，False 表示条件不满足（回退到 mock）。
        """
        if not self.api_key:
            print("[警告] 未检测到 OPENAI_API_KEY 或 ANTHROPIC_AUTH_TOKEN 环境变量，保持在 mock 模式")
            return False

        try:
            # 尝试导入 anthropic SDK
            import anthropic  # noqa: F401

            self._client = anthropic.Anthropic(
                base_url=self.base_url,
                api_key=self.api_key,
            )
            self.mode = "api"
            print(f"[信息] 已切换到 API 模式（模型: {self.model}）")
            return True
        except ImportError:
            print("[警告] 未安装 anthropic SDK，请执行: pip install anthropic")
            print("[信息] 保持在 mock 模式")
            return False

    # ── 私有方法 ──────────────────────────────────────────────

    def _chat_mock(self, message: str) -> str:
        """Mock 模式：模拟 LLM 回复（用于开发测试）。"""
        return (
            f"[LLM 模拟回复] 我收到了你的消息：「{message}」\n"
            f"（当前为 mock 模式，请使用 --api 参数切换到真实大模型）"
        )

    def _chat_api(self, message: str) -> str:
        """API 模式：调用 DeepSeek 大模型获取回复。"""
        # 构造系统提示词
        system_prompt: str = (
            "你是一个名叫 04EmotionBot 的情感聊天机器人。"
            "你友善、热情，喜欢用中文与人交流。"
            "回答简洁明了，控制在 3-5 句话以内。"
        )

        try:
            # 如果 _client 尚未初始化（直接从 api 模式启动的情况）
            if self._client is None:
                import anthropic

                if not self.api_key:
                    return "[错误] 未配置 API Key，无法调用大模型"

                self._client = anthropic.Anthropic(
                    base_url=self.base_url,
                    api_key=self.api_key,
                )

            response = self._client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": message},
                ],
            )

            # 提取回复文本（跳过 ThinkingBlock，只取 TextBlock）
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
            # 兜底：如果没有 TextBlock，返回第一个 block 的字符串形式
            return str(response.content[0])

        except Exception as e:
            # API 调用失败时返回错误提示，不抛出异常
            return (
                f"[API 调用失败] {type(e).__name__}: {e}\n"
                f"请检查网络连接和 API Key 配置。"
            )
