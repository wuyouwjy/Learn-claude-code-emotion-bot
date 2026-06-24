"""
s08_multimodal_emotional_agent — 单元测试

测试 SpeechToText / TextToSpeech / ImageEmotionDetector / MultimodalManager / ChatBot
"""

import os, sys, tempfile
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from multimodal_chatbot import ChatBot
from multimodal_emotion_detector import EmotionDetector
from multimodal_llm_client import LLMClient
from multimodal_manager import MultimodalManager
from multimodal_memory import Memory
from multimodal_persona import PersonaSelector
from speech.speech_to_text import SpeechToText
from speech.text_to_speech import TextToSpeech
from vision.image_emotion_detector import ImageEmotionDetector


# ════════════════════════════════════════════════════════════════
# SpeechToText
# ════════════════════════════════════════════════════════════════

class TestSpeechToText:
    def test_transcribe_happy(self):
        stt = SpeechToText()
        result = stt.transcribe_file("happy.wav")
        assert "升职" in result or "开心" in result

    def test_transcribe_sad(self):
        stt = SpeechToText()
        result = stt.transcribe_file("sad.wav")
        assert "难过" in result or "考试" in result

    def test_transcribe_angry(self):
        stt = SpeechToText()
        result = stt.transcribe_file("angry.wav")
        assert "气死" in result or "甲方" in result

    def test_transcribe_unknown_audio(self):
        stt = SpeechToText()
        result = stt.transcribe_file("unknown.wav")
        assert len(result) > 0

    def test_transcribe_returns_string(self):
        stt = SpeechToText()
        assert isinstance(stt.transcribe_file("happy.wav"), str)

    def test_transcribe_via_transcribe_method(self):
        stt = SpeechToText()
        result = stt.transcribe(audio_path="sad.wav")
        assert "难过" in result or "考试" in result

    def test_engine_default(self):
        stt = SpeechToText()
        assert stt.engine == "mock"


# ════════════════════════════════════════════════════════════════
# TextToSpeech
# ════════════════════════════════════════════════════════════════

class TestTextToSpeech:
    @pytest.fixture
    def tts(self):
        with tempfile.TemporaryDirectory() as tmp:
            yield TextToSpeech(output_dir=tmp)

    def test_synthesize_creates_file(self, tts):
        path = tts.synthesize("你好世界")
        assert os.path.exists(path)

    def test_synthesize_with_persona(self, tts):
        path = tts.synthesize("你好", persona_name="温柔陪伴型")
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "温柔" in content or "soft_female" in content

    def test_synthesize_returns_string(self, tts):
        path = tts.synthesize("测试")
        assert isinstance(path, str)

    def test_speak_does_not_crash(self, tts):
        tts.speak("测试朗读", "理性分析型")

    def test_engine_default(self, tts):
        assert tts.engine == "mock"


# ════════════════════════════════════════════════════════════════
# ImageEmotionDetector
# ════════════════════════════════════════════════════════════════

class TestImageEmotionDetector:
    def test_detect_happy_face(self):
        det = ImageEmotionDetector()
        result = det.detect_file("happy_face.jpg")
        assert result["emotion"] == "happy"

    def test_detect_sad_face(self):
        det = ImageEmotionDetector()
        result = det.detect_file("sad_face.jpg")
        assert result["emotion"] == "sad"

    def test_detect_angry_face(self):
        det = ImageEmotionDetector()
        result = det.detect_file("angry_face.jpg")
        assert result["emotion"] == "angry"

    def test_detect_surprised_face(self):
        det = ImageEmotionDetector()
        result = det.detect_file("surprised_face.jpg")
        assert result["emotion"] == "surprised"

    def test_detect_neutral_face(self):
        det = ImageEmotionDetector()
        result = det.detect_file("neutral_face.jpg")
        assert result["emotion"] == "neutral"

    def test_detect_keyword_smile(self):
        det = ImageEmotionDetector()
        result = det.detect_file("smile_selfie.png")
        assert result["emotion"] == "happy"

    def test_detect_keyword_cry(self):
        det = ImageEmotionDetector()
        result = det.detect_file("i_am_cry_today.jpg")
        assert result["emotion"] == "sad"

    def test_detect_unknown(self):
        det = ImageEmotionDetector()
        result = det.detect_file("random_photo.jpg")
        assert result["emotion"] == "neutral"

    def test_detect_returns_dict(self):
        det = ImageEmotionDetector()
        result = det.detect_file("happy_face.jpg")
        assert "emotion" in result
        assert "confidence" in result
        assert "source" in result
        assert "image_path" in result

    def test_emotion_to_text_emotion(self):
        assert ImageEmotionDetector.emotion_to_text_emotion("happy") == "happy"
        assert ImageEmotionDetector.emotion_to_text_emotion("sad") == "sad"
        assert ImageEmotionDetector.emotion_to_text_emotion("surprised") == "excited"
        assert ImageEmotionDetector.emotion_to_text_emotion("unknown") == "neutral"


# ════════════════════════════════════════════════════════════════
# MultimodalManager
# ════════════════════════════════════════════════════════════════

class TestMultimodalManager:
    @pytest.fixture
    def mgr(self):
        return MultimodalManager()

    @pytest.fixture
    def deps(self):
        return {
            "emotion_detector": EmotionDetector(mode="rule"),
            "persona_selector": PersonaSelector(),
            "memory": Memory(),
            "llm": LLMClient(mode="mock"),
        }

    def test_process_text(self, mgr, deps):
        result = mgr.process_text("你好", persona_name="温柔陪伴型", **deps)
        assert "text_response" in result
        assert result["modality"] == "text"
        assert "audio_path" in result

    def test_process_audio(self, mgr, deps):
        result = mgr.process_audio("sad.wav", **deps)
        assert "text_response" in result
        assert result["modality"] == "audio"
        assert "transcribed_text" in result

    def test_process_image(self, mgr, deps):
        result = mgr.process_image("happy_face.jpg", **deps)
        assert "text_response" in result
        assert result["modality"] == "image"
        assert result["visual_emotion"] == "happy"

    def test_stats_tracking(self, mgr, deps):
        mgr.process_text("hello", **deps)
        mgr.process_audio("happy.wav", **deps)
        mgr.process_image("sad_face.jpg", **deps)
        # process_audio 内部调用 process_text → text_inputs 递增 2 次
        assert mgr.stats["text_inputs"] == 2
        assert mgr.stats["audio_inputs"] == 1
        assert mgr.stats["image_inputs"] == 1
        assert mgr.stats["tts_outputs"] >= 1


# ════════════════════════════════════════════════════════════════
# ChatBot (多模态版)
# ════════════════════════════════════════════════════════════════

class TestMultimodalChatBot:
    @pytest.fixture
    def bot(self):
        return ChatBot(llm_mode="mock", emotion_mode="rule")

    def test_chat_text_returns_dict(self, bot):
        result = bot.chat_text("你好")
        assert isinstance(result, dict)
        assert "text_response" in result
        assert result["modality"] == "text"

    def test_chat_audio_returns_dict(self, bot):
        result = bot.chat_audio("happy.wav")
        assert isinstance(result, dict)
        assert "transcribed_text" in result
        assert result["modality"] == "audio"

    def test_chat_image_returns_dict(self, bot):
        result = bot.chat_image("sad_face.jpg")
        assert isinstance(result, dict)
        assert result["visual_emotion"] == "sad"
        assert result["modality"] == "image"

    def test_reply_backwards_compat(self, bot):
        result = bot.reply("你好")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_speak(self, bot):
        bot.speak("测试语音输出")

    def test_get_stats(self, bot):
        bot.chat_text("hello")
        stats = bot.get_stats()
        assert stats["text_inputs"] >= 1

    def test_self_intro(self):
        assert "s08" in ChatBot.SELF_INTRO or "多模态" in ChatBot.SELF_INTRO

    def test_memory_still_works(self, bot):
        bot.chat_text("我叫小明")
        assert bot.memory.long_term["user_profile"]["name"] == "小明"
