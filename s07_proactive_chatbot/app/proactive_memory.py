"""
s07_proactive_chatbot — Memory 模块（短期 + 长期记忆 + JSON 持久化）
"""

import json, os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


class Memory:
    DEFAULT_STORAGE_PATH = str(Path(__file__).resolve().parent.parent / "storage" / "memory_store.json")
    FACT_PATTERNS = [
        ("我叫", "name"), ("我是", "name"), ("我的名字是", "name"),
        ("我喜欢", "preference"), ("我热爱", "preference"), ("我讨厌", "preference"),
        ("我在做", "topic"), ("我在学", "topic"), ("我的工作是", "topic"),
        ("我最近", "event"),
    ]

    def __init__(self, storage_path=None):
        self.storage_path = storage_path or self.DEFAULT_STORAGE_PATH
        self.max_short_term = 10
        self.short_term = []
        self.long_term = {
            "user_profile": {"name": "", "preferences": [], "topics": []},
            "emotion_history": [], "important_events": [],
        }
        self._load()

    def add_short_term(self, role, content):
        self.short_term.append({"role": role, "content": content})
        while len(self.short_term) > self.max_short_term: self.short_term.pop(0)

    def get_short_term_context(self, limit=6):
        recent = self.short_term[-limit:] if len(self.short_term) > limit else self.short_term
        if not recent: return "（暂无对话历史）"
        return "【最近对话】\n" + "\n".join(
            f"{'用户' if m['role'] == 'user' else '机器人'}：{m['content']}" for m in recent
        )

    def retrieve_relevant_memory(self, text):
        parts = []
        p = self.long_term.get("user_profile", {})
        pl = []
        if p.get("name"): pl.append(f"  - 称呼：{p['name']}")
        if p.get("preferences"): pl.append(f"  - 偏好：{', '.join(p['preferences'][-5:])}")
        if p.get("topics"): pl.append(f"  - 话题：{', '.join(p['topics'][-5:])}")
        if pl: parts.append("【用户画像】\n" + "\n".join(pl))
        eh = self.long_term.get("emotion_history", [])
        if eh:
            parts.append("【近期情绪轨迹】\n" + "\n".join(
                f"  - {e['timestamp']} | {e['emotion']} | {e['trigger']}" for e in eh[-3:]
            ))
        ev = self.long_term.get("important_events", [])
        if ev:
            parts.append("【重要事件】\n" + "\n".join(
                f"  - {e['timestamp']} | {e['event']}" for e in ev[-3:]
            ))
        return "\n\n".join(parts) if parts else "（暂无用户记忆）"

    def update_memory(self, user_text, emotion):
        self._extract_facts(user_text)
        self._record_emotion(emotion, user_text)
        self._save()

    def _extract_facts(self, text):
        profile = self.long_term["user_profile"]
        for pat, cat in self.FACT_PATTERNS:
            if pat in text:
                idx = text.find(pat) + len(pat)
                ext = text[idx:].strip()
                for p in ["，", "。", "！", "？", ",", ".", "!", "?", "；", ";"]:
                    pi = ext.find(p)
                    if pi > 0: ext = ext[:pi]
                ext = ext.strip()[:50]
                if not ext: continue
                if cat == "name": profile["name"] = ext
                elif cat == "preference":
                    if ext not in profile["preferences"]: profile["preferences"].append(ext)
                elif cat == "topic":
                    if ext not in profile["topics"]: profile["topics"].append(ext)
                elif cat == "event":
                    self.long_term["important_events"].append({"timestamp": self._now(), "event": ext})
        profile["preferences"] = list(dict.fromkeys(profile["preferences"]))[-10:]
        profile["topics"] = list(dict.fromkeys(profile["topics"]))[-10:]
        self.long_term["important_events"] = self.long_term["important_events"][-20:]

    def _record_emotion(self, emotion, trigger):
        self.long_term["emotion_history"].append({
            "timestamp": self._now(), "emotion": emotion, "trigger": trigger[:30],
        })
        self.long_term["emotion_history"] = self.long_term["emotion_history"][-50:]

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(self.long_term, f, ensure_ascii=False, indent=2)
        except Exception as e: print(f"[警告] 记忆保存失败: {e}")

    def _load(self):
        if not os.path.exists(self.storage_path): return
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f: data = json.load(f)
            if "user_profile" in data: self.long_term["user_profile"].update(data["user_profile"])
            if "emotion_history" in data: self.long_term["emotion_history"] = data["emotion_history"]
            if "important_events" in data: self.long_term["important_events"] = data["important_events"]
        except Exception: pass

    def clear(self):
        self.short_term = []
        self.long_term = {"user_profile": {"name": "", "preferences": [], "topics": []},
                           "emotion_history": [], "important_events": []}
        self._save()

    def summary(self):
        p = self.long_term["user_profile"]
        parts = []
        if p.get("name"): parts.append(f"称呼：{p['name']}")
        if p.get("preferences"): parts.append(f"偏好：{', '.join(p['preferences'])}")
        if p.get("topics"): parts.append(f"话题：{', '.join(p['topics'])}")
        parts.append(f"情绪记录：{len(self.long_term.get('emotion_history', []))} 条")
        parts.append(f"重要事件：{len(self.long_term.get('important_events', []))} 条")
        parts.append(f"短期对话：{len(self.short_term)} 轮")
        return "\n".join(parts)

    @staticmethod
    def _now(): return datetime.now().strftime("%Y-%m-%d %H:%M")
