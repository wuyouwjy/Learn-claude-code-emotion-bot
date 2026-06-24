"""
s08_multimodal_emotional_agent — Speech-to-Text 模块

将语音输入转换为文本。
默认使用模拟实现（基于文件名返回预设文本），
预留接入 Whisper / FunASR / SenseVoice 等真实引擎的扩展接口。
"""

import os
from pathlib import Path
from typing import Optional


class SpeechToText:
    """语音转文本引擎。

    当前为模拟实现：根据音频文件名返回预设的文本映射。
    未来可替换为 Whisper、FunASR 等真实 ASR 引擎。

    扩展接口：
      - transcribe_file(audio_path) → str
      - 只需替换此方法即可接入真实模型
    """

    # ── 模拟语音文件 → 文本映射 ──────────────────────────────
    # 用于演示多模态能力，文件名匹配（大小写不敏感）
    MOCK_AUDIO_MAP: dict[str, str] = {
        "happy.wav": "今天好开心啊，升职了！",
        "sad.wav": "我很难过，考试没考好...",
        "angry.wav": "气死我了，甲方又改了第八版方案！",
        "anxious.wav": "明天要面试，好焦虑，睡不着觉。",
        "excited.wav": "太激动了！我终于学会了Python！",
        "lonely.wav": "一个人在这座城市里，好孤单。",
        "neutral.wav": "今天天气不错，帮我查一下明天的安排。",
        "greeting.wav": "你好，我是新来的用户。",
        "hello.wav": "你好呀，很高兴认识你！",
    }

    def __init__(self, engine: str = "mock") -> None:
        """初始化语音转文本引擎。

        Args:
            engine: 引擎类型，"mock"（默认）或未来支持的 "whisper"/"funasr" 等。
        """
        self.engine: str = engine

    def transcribe_file(self, audio_path: str) -> str:
        """将音频文件转录为文本。

        Args:
            audio_path: 音频文件路径（.wav / .mp3 / .m4a 等）。

        Returns:
            str: 转录后的文本。
        """
        if self.engine == "mock":
            return self._mock_transcribe(audio_path)
        else:
            return self._real_transcribe(audio_path)

    def transcribe(self, audio_data: Optional[bytes] = None, audio_path: str = "") -> str:
        """通用语音转录入口。

        Args:
            audio_data: 音频二进制数据（预留，未来支持流式）。
            audio_path: 音频文件路径。

        Returns:
            str: 转录文本。
        """
        if audio_path:
            return self.transcribe_file(audio_path)
        if audio_data:
            # 预留：流式语音识别
            return "[模拟] 从音频流识别：用户似乎说了些什么..."
        return "[错误] 未提供音频输入"

    # ── 模拟实现 ──────────────────────────────────────────────

    def _mock_transcribe(self, audio_path: str) -> str:
        """模拟语音识别：根据文件名返回映射文本。

        优先精确匹配文件名 → 部分匹配 → 默认提示。
        """
        filename = os.path.basename(audio_path).lower()

        # 精确匹配
        if filename in self.MOCK_AUDIO_MAP:
            return f"[语音识别] {self.MOCK_AUDIO_MAP[filename]}"

        # 部分匹配（文件名中包含情感词）
        for key, text in self.MOCK_AUDIO_MAP.items():
            if key.replace(".wav", "") in filename:
                return f"[语音识别] {text}"

        # 默认
        return f"[语音识别] 音频文件 '{filename}' 已接收，内容待识别..."

    # ── 真实引擎接口（预留）───────────────────────────────────

    def _real_transcribe(self, audio_path: str) -> str:
        """真实语音识别接口（预留）。

        未来接入 Whisper 等模型时在此实现。

        示例（接入 openai-whisper）：
            import whisper
            model = whisper.load_model("base")
            result = model.transcribe(audio_path)
            return result["text"]
        """
        # 暂未接入真实引擎，回退到模拟
        return self._mock_transcribe(audio_path)
