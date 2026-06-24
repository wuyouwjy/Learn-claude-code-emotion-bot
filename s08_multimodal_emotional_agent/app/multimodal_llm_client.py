"""s08 LLMClient 模块"""
import os
from typing import Optional

class LLMClient:
    DEFAULT_BASE_URL = "https://api.deepseek.com/anthropic"
    DEFAULT_MODEL = "deepseek-v4-pro"
    DEFAULT_MAX_TOKENS = 1024
    DEFAULT_SYSTEM_PROMPT = "你是 04EmotionBot，一个多模态情感聊天机器人。友善热情，中文交流。"

    def __init__(self, mode="mock", base_url=None, model=None, max_tokens=1024):
        self.mode = mode; self.max_tokens = max_tokens
        self.base_url = base_url or os.getenv("ANTHROPIC_BASE_URL") or self.DEFAULT_BASE_URL
        self.model = model or os.getenv("ANTHROPIC_MODEL") or self.DEFAULT_MODEL
        self.api_key = os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN")
        self._client = None

    def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        if self.mode == "api": return self._chat_api(message, system_prompt)
        return self._chat_mock(message, system_prompt)

    def enable_api(self) -> bool:
        if not self.api_key: print("[警告] 未检测到 API Key"); return False
        try:
            import anthropic
            self._client = anthropic.Anthropic(base_url=self.base_url, api_key=self.api_key)
            self.mode = "api"; print(f"[信息] API 模式（模型: {self.model}）"); return True
        except ImportError: print("[警告] 未安装 anthropic SDK"); return False

    def _chat_mock(self, msg, sp=None):
        i = f"\n[Prompt] {sp[:120]}..." if sp else ""
        return f"[LLM 模拟] 「{msg}」{i}"

    def _chat_api(self, msg, sp=None):
        sp = sp or self.DEFAULT_SYSTEM_PROMPT
        try:
            if self._client is None:
                import anthropic
                if not self.api_key: return "[错误] 未配置 API Key"
                self._client = anthropic.Anthropic(base_url=self.base_url, api_key=self.api_key)
            resp = self._client.messages.create(model=self.model, max_tokens=self.max_tokens,
                system=sp, messages=[{"role":"user","content":msg}])
            for b in resp.content:
                if hasattr(b,"text"): return b.text
            return str(resp.content[0])
        except Exception as e: return f"[API 失败] {type(e).__name__}: {e}"
