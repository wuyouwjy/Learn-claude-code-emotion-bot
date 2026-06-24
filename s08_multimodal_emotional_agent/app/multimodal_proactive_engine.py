"""s08 ProactiveEngine 模块（主动陪伴引擎，与 s07 功能一致）"""
from collections import Counter
from datetime import datetime
from typing import Any, Optional


class ProactiveEngine:
    def __init__(self, memory, emotion_detector, persona_selector, llm, cooldown_seconds=120):
        self.memory = memory; self.emotion_detector = emotion_detector
        self.persona_selector = persona_selector; self.llm = llm
        self.cooldown_seconds = cooldown_seconds
        self.consecutive_negative_threshold = 3
        self.last_proactive_time = None
        self.negative_emotions = {"sad","angry","anxious","lonely"}
        self._trigger_reason = ""

    def should_proactive_talk(self, current_time=None):
        now = current_time or datetime.now()
        if self.last_proactive_time and (now - self.last_proactive_time).total_seconds() < self.cooldown_seconds: return False
        if self._check_consecutive_negative(): self._trigger_reason = "consecutive_negative"; return True
        if self._check_memory_stress(): self._trigger_reason = "memory_stress"; return True
        if self._check_time_greeting(now): self._trigger_reason = "time_greeting"; return True
        return False

    def generate_proactive_message(self):
        persona = self.persona_selector.current_persona
        trend = self.analyze_emotion_trend()
        prompt = self._build_proactive_prompt(persona, trend)
        msg = self.llm.chat("请主动向用户说一句话", system_prompt=prompt)
        self.last_proactive_time = datetime.now()
        return msg.strip()

    def analyze_emotion_trend(self, lookback=5):
        history = self.memory.long_term.get("emotion_history",[])
        recent = history[-lookback:] if len(history) > lookback else history
        if not recent: return {"recent_emotions":[],"dominant_emotion":"neutral","negative_ratio":0.0,"trend":"stable","consecutive_negative":0}
        emotions = [e["emotion"] for e in recent]
        neg_count = sum(1 for e in emotions if e in self.negative_emotions)
        dominant = Counter(emotions).most_common(1)[0][0]
        mid = len(emotions)//2
        fh_neg = sum(1 for e in emotions[:mid] if e in self.negative_emotions)/max(mid,1)
        sh_neg = sum(1 for e in emotions[mid:] if e in self.negative_emotions)/max(len(emotions)-mid,1)
        trend = "worsening" if sh_neg > fh_neg+0.2 else ("improving" if sh_neg < fh_neg-0.2 else "stable")
        consecutive = 0
        for e in reversed(emotions):
            if e in self.negative_emotions: consecutive += 1
            else: break
        return {"recent_emotions":emotions,"dominant_emotion":dominant,"negative_ratio":round(neg_count/len(emotions),2),"trend":trend,"consecutive_negative":consecutive}

    @property
    def trigger_reason(self): return self._trigger_reason

    def _check_consecutive_negative(self): return self.analyze_emotion_trend()["consecutive_negative"] >= self.consecutive_negative_threshold

    def _check_memory_stress(self):
        stress_kw = ["压力","忙","累","加班","考试","面试","焦虑","烦躁","失眠","熬夜","项目","截止","stress","busy","tired","deadline"]
        profile = self.memory.long_term.get("user_profile",{})
        search_text = " ".join(profile.get("preferences",[])+profile.get("topics",[])).lower()
        for kw in stress_kw:
            if kw in search_text: return True
        for ev in self.memory.long_term.get("important_events",[])[-3:]:
            for kw in stress_kw:
                if kw in ev.get("event","").lower(): return True
        return False

    def _check_time_greeting(self, now):
        if self.last_proactive_time is None: return True
        return (now - self.last_proactive_time).total_seconds() > 1800

    def _build_proactive_prompt(self, persona, trend):
        reason_cn = {"consecutive_negative":"用户最近连续表现出负面情绪","memory_stress":"记忆显示用户可能正面临压力","time_greeting":"这是一个合适的问候时机"}.get(self._trigger_reason,"主动关心用户")
        hint = ""
        if trend["dominant_emotion"] in self.negative_emotions: hint += f"用户最近主要情绪是 {trend['dominant_emotion']}，"
        if trend["trend"] == "worsening": hint += "情绪有恶化趋势，需要更多关心。"
        return f"你当前的身份是：{persona.name}（{persona.style}）\n{persona.prompt}\n\n【主动发言场景】\n触发原因：{reason_cn}\n{hint}\n\n请以该人格的风格主动向用户说一句关怀的话。要求：1-2句话，自然不做作，严格保持人格风格。只输出你要说的话。"
