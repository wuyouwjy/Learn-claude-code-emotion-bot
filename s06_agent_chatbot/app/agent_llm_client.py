"""
s06_agent_chatbot — LLMClient 模块（Agent 版）

支持动态 system_prompt + 工具调用结果润色。
"""

import os
from typing import Optional


class LLMClient:
    """大模型客户端。"""

    DEFAULT_BASE_URL: str = "https://api.deepseek.com/anthropic"
    DEFAULT_MODEL: str = "deepseek-v4-pro"
    DEFAULT_MAX_TOKENS: int = 1024

    DEFAULT_SYSTEM_PROMPT: str = (
        "你是一个名叫 04EmotionBot 的情感聊天机器人。"
        "你友善、热情，喜欢用中文与人交流。回答简洁明了。"
    )

    def __init__(self, mode: str = "mock", base_url: Optional[str] = None,
                 model: Optional[str] = None, max_tokens: int = DEFAULT_MAX_TOKENS) -> None:
        self.mode = mode
        self.max_tokens = max_tokens
        self.base_url = base_url or os.getenv("ANTHROPIC_BASE_URL") or self.DEFAULT_BASE_URL
        self.model = model or os.getenv("ANTHROPIC_MODEL") or self.DEFAULT_MODEL
        self.api_key = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN")
        self._client: Optional[object] = None

    def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        if self.mode == "api":
            return self._chat_api(message, system_prompt)
        return self._chat_mock(message, system_prompt)

    def enable_api(self) -> bool:
        if not self.api_key:
            print("[警告] 未检测到 API Key，保持在 mock 模式")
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
        info = f"\n[System Prompt] {system_prompt[:150]}..." if system_prompt else ""
        return f"[LLM 模拟回复] 收到：「{message}」{info}\n（当前为 mock 模式）"

    def _chat_api(self, message: str, system_prompt: Optional[str] = None) -> str:
        final_sp = system_prompt or self.DEFAULT_SYSTEM_PROMPT
        try:
            if self._client is None:
                import anthropic
                if not self.api_key:
                    return "[错误] 未配置 API Key"
                self._client = anthropic.Anthropic(base_url=self.base_url, api_key=self.api_key)
            resp = self._client.messages.create(
                model=self.model, max_tokens=self.max_tokens,
                system=final_sp, messages=[{"role": "user", "content": message}],
            )
            for block in resp.content:
                if hasattr(block, "text"):
                    return block.text
            return str(resp.content[0])
        except Exception as e:
            return f"[API 调用失败] {type(e).__name__}: {e}"
