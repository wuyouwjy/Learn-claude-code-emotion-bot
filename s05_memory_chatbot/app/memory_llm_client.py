"""
s05_memory_chatbot — LLMClient 模块

与 s04 的 LLMClient 功能一致，支持动态 system_prompt + 记忆上下文注入。
"""

import os
from typing import Optional


class LLMClient:
    """大模型客户端（记忆增强版）。"""

    DEFAULT_BASE_URL: str = "https://api.deepseek.com/anthropic"
    DEFAULT_MODEL: str = "deepseek-v4-pro"
    DEFAULT_MAX_TOKENS: int = 1024

    DEFAULT_SYSTEM_PROMPT: str = (
        "你是一个名叫 04EmotionBot 的情感聊天机器人。"
        "你友善、热情，喜欢用中文与人交流。"
        "回答简洁明了，控制在 3-5 句话以内。"
    )

    def __init__(
        self,
        mode: str = "mock",
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        max_tokens: int = DEFAULT_MAX_TOKENS,
    ) -> None:
        self.mode: str = mode
        self.max_tokens: int = max_tokens
        self.base_url: str = (
            base_url or os.getenv("ANTHROPIC_BASE_URL") or self.DEFAULT_BASE_URL
        )
        self.model: str = (
            model or os.getenv("ANTHROPIC_MODEL") or self.DEFAULT_MODEL
        )
        self.api_key: Optional[str] = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN")
        self._client: Optional[object] = None

    def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        """发送消息并获取 LLM 回复。"""
        if self.mode == "api":
            return self._chat_api(message, system_prompt)
        else:
            return self._chat_mock(message, system_prompt)

    def enable_api(self) -> bool:
        """尝试切换到 API 模式。"""
        if not self.api_key:
            print("[警告] 未检测到 API Key 环境变量，保持在 mock 模式")
            return False
        try:
            import anthropic
            self._client = anthropic.Anthropic(base_url=self.base_url, api_key=self.api_key)
            self.mode = "api"
            print(f"[信息] 已切换到 API 模式（模型: {self.model}）")
            return True
        except ImportError:
            print("[警告] 未安装 anthropic SDK")
            return False

    def _chat_mock(self, message: str, system_prompt: Optional[str] = None) -> str:
        prompt_info: str = ""
        if system_prompt:
            prompt_info = f"\n[System Prompt] {system_prompt[:200]}..."
        return (
            f"[LLM 模拟回复] 我收到了你的消息：「{message}」{prompt_info}\n"
            f"（当前为 mock 模式）"
        )

    def _chat_api(self, message: str, system_prompt: Optional[str] = None) -> str:
        final_system_prompt: str = system_prompt or self.DEFAULT_SYSTEM_PROMPT
        try:
            if self._client is None:
                import anthropic
                if not self.api_key:
                    return "[错误] 未配置 API Key"
                self._client = anthropic.Anthropic(base_url=self.base_url, api_key=self.api_key)
            response = self._client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=final_system_prompt,
                messages=[{"role": "user", "content": message}],
            )
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
            return str(response.content[0])
        except Exception as e:
            return f"[API 调用失败] {type(e).__name__}: {e}"
