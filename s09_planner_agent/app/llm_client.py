"""
s09_planner_agent — LLMClient 模块（LLM 客户端）

基于 s08 的 LLMClient，支持 mock 和 API 两种模式。
s09 以 Mock 模式为主，专注于规划逻辑的验证。
"""

import os
from typing import Optional


class LLMClient:
    """LLM 客户端（Mock / API 双模式）。"""

    DEFAULT_BASE_URL = "https://api.deepseek.com/anthropic"
    DEFAULT_MODEL = "deepseek-v4-pro"
    DEFAULT_MAX_TOKENS = 1024
    DEFAULT_SYSTEM_PROMPT = (
        "你是 04EmotionBot，一个具备自主规划能力的情感聊天机器人。"
        "友善热情，中文交流。你擅长理解复杂任务并制定执行计划。"
    )

    def __init__(
        self,
        mode: str = "mock",
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        max_tokens: int = 1024,
    ) -> None:
        self.mode = mode
        self.max_tokens = max_tokens
        self.base_url = (
            base_url
            or os.getenv("ANTHROPIC_BASE_URL")
            or self.DEFAULT_BASE_URL
        )
        self.model = (
            model
            or os.getenv("ANTHROPIC_MODEL")
            or self.DEFAULT_MODEL
        )
        self.api_key = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN")
        self._client = None

    def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        """发送对话消息。

        Args:
            message: 用户消息。
            system_prompt: 系统提示词。

        Returns:
            str: 模型回复。
        """
        if self.mode == "api":
            return self._chat_api(message, system_prompt)
        return self._chat_mock(message, system_prompt)

    def enable_api(self) -> bool:
        """尝试切换到 API 模式。"""
        if not self.api_key:
            print("[警告] 未检测到 API Key")
            return False
        try:
            import anthropic
            self._client = anthropic.Anthropic(
                base_url=self.base_url, api_key=self.api_key
            )
            self.mode = "api"
            print(f"[信息] API 模式（模型: {self.model}）")
            return True
        except ImportError:
            print("[警告] 未安装 anthropic SDK")
            return False

    def _chat_mock(self, msg: str, sp: Optional[str] = None) -> str:
        """Mock 模式回复。"""
        info = f"\n[Prompt] {sp[:120]}..." if sp else ""
        return f"[LLM 模拟] 「{msg}」{info}"

    def _chat_api(self, msg: str, sp: Optional[str] = None) -> str:
        """API 模式回复。"""
        sp = sp or self.DEFAULT_SYSTEM_PROMPT
        try:
            if self._client is None:
                import anthropic
                if not self.api_key:
                    return "[错误] 未配置 API Key"
                self._client = anthropic.Anthropic(
                    base_url=self.base_url, api_key=self.api_key
                )
            resp = self._client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=sp,
                messages=[{"role": "user", "content": msg}],
            )
            for b in resp.content:
                if hasattr(b, "text"):
                    return b.text
            return str(resp.content[0])
        except Exception as e:
            return f"[API 失败] {type(e).__name__}: {e}"
