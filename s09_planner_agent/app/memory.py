"""
s09_planner_agent — Memory 模块（记忆系统）

基于 s08 的记忆模块，为 s09 新增规划相关的能力：
  - 保存用户的任务规划偏好
  - 记录历史规划任务和结果
  - 短期对话 + 长期记忆 + JSON 持久化
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


class Memory:
    """记忆系统（短期 + 长期 + 规划记忆）。

    新增 overrides:
      - plan_history: 保存历史规划记录
      - user_preferred_style: 用户偏好的规划风格
    """

    DEFAULT_STORAGE_PATH = str(
        Path(__file__).resolve().parent.parent / "storage" / "memory_store.json"
    )

    FACT_PATTERNS = [
        ("我叫", "name"), ("我是", "name"), ("我的名字是", "name"),
        ("我喜欢", "preference"), ("我热爱", "preference"), ("我讨厌", "preference"),
        ("我在做", "topic"), ("我在学", "topic"), ("我的工作是", "topic"),
        ("我最近", "event"),
    ]

    def __init__(self, storage_path: Optional[str] = None) -> None:
        self.storage_path = storage_path or self.DEFAULT_STORAGE_PATH
        self.max_short_term = 10
        self.short_term: list[dict[str, str]] = []
        self.long_term: dict[str, Any] = {
            "user_profile": {"name": "", "preferences": [], "topics": []},
            "emotion_history": [],
            "important_events": [],
            # s09 新增
            "plan_history": [],       # 规划历史
            "task_preferences": {},   # 用户任务偏好
        }
        self._load()

    # ── 短期记忆 ──────────────────────────────────────────────────

    def add_short_term(self, role: str, content: str) -> None:
        """添加一条短期记忆。"""
        self.short_term.append({"role": role, "content": content})
        while len(self.short_term) > self.max_short_term:
            self.short_term.pop(0)

    def get_short_term_context(self, limit: int = 6) -> str:
        """获取短期对话上下文。"""
        recent = (
            self.short_term[-limit:]
            if len(self.short_term) > limit
            else self.short_term
        )
        if not recent:
            return "（暂无对话历史）"
        return (
            "【最近对话】\n"
            + "\n".join(
                f"{'用户' if m['role'] == 'user' else '机器人'}：{m['content']}"
                for m in recent
            )
        )

    # ── 长期记忆 ──────────────────────────────────────────────────

    def retrieve_relevant_memory(self, text: str) -> str:
        """检索与当前输入相关的长期记忆。"""
        parts = []

        # 用户画像
        p = self.long_term.get("user_profile", {})
        pl = []
        if p.get("name"):
            pl.append(f"  - 称呼：{p['name']}")
        if p.get("preferences"):
            pl.append(f"  - 偏好：{', '.join(p['preferences'][-5:])}")
        if p.get("topics"):
            pl.append(f"  - 话题：{', '.join(p['topics'][-5:])}")
        if pl:
            parts.append("【用户画像】\n" + "\n".join(pl))

        # 情绪历史
        eh = self.long_term.get("emotion_history", [])
        if eh:
            parts.append(
                "【近期情绪轨迹】\n"
                + "\n".join(
                    f"  - {e['timestamp']} | {e['emotion']} | {e['trigger']}"
                    for e in eh[-3:]
                )
            )

        # 重要事件
        ev = self.long_term.get("important_events", [])
        if ev:
            parts.append(
                "【重要事件】\n"
                + "\n".join(
                    f"  - {e['timestamp']} | {e['event']}"
                    for e in ev[-3:]
                )
            )

        # s09 新增：规划历史
        ph = self.long_term.get("plan_history", [])
        if ph:
            parts.append(
                "【历史规划】\n"
                + "\n".join(
                    f"  - {h['timestamp']} | {h['task'][:50]} | 状态：{h['status']}"
                    for h in ph[-3:]
                )
            )

        return "\n\n".join(parts) if parts else "（暂无用户记忆）"

    def update_memory(self, user_text: str, emotion: str) -> None:
        """更新记忆（抽取事实 + 记录情绪）。"""
        self._extract_facts(user_text)
        self._record_emotion(emotion, user_text)
        self._save()

    # ── s09 新增：规划记忆 ────────────────────────────────────────

    def add_plan_record(
        self, task: str, status: str, plan_version: int, steps_count: int
    ) -> None:
        """记录一次规划执行。

        Args:
            task: 任务描述。
            status: 最终状态。
            plan_version: 计划版本号。
            steps_count: 步骤数。
        """
        self.long_term["plan_history"].append({
            "timestamp": self._now(),
            "task": task,
            "status": status,
            "plan_version": plan_version,
            "steps_count": steps_count,
        })
        # 保留最近 50 条规划记录
        self.long_term["plan_history"] = self.long_term["plan_history"][-50:]
        self._save()

    def set_task_preference(self, key: str, value: Any) -> None:
        """设置用户的任务偏好。"""
        self.long_term["task_preferences"][key] = value
        self._save()

    def get_task_preference(self, key: str, default: Any = None) -> Any:
        """获取用户的任务偏好。"""
        return self.long_term.get("task_preferences", {}).get(key, default)

    # ── 内部方法 ──────────────────────────────────────────────────

    def _extract_facts(self, text: str) -> None:
        """从用户文本中抽取事实信息。"""
        p = self.long_term["user_profile"]
        for pat, cat in self.FACT_PATTERNS:
            if pat in text:
                idx = text.find(pat) + len(pat)
                ext = text[idx:].strip()
                for sep in ["，", "。", "！", "？", ",", ".", "!", "?", "；", ";"]:
                    pi = ext.find(sep)
                    if pi > 0:
                        ext = ext[:pi]
                ext = ext.strip()[:50]
                if not ext:
                    continue
                if cat == "name":
                    p["name"] = ext
                elif cat == "preference":
                    if ext not in p["preferences"]:
                        p["preferences"].append(ext)
                elif cat == "topic":
                    if ext not in p["topics"]:
                        p["topics"].append(ext)
                elif cat == "event":
                    self.long_term["important_events"].append({
                        "timestamp": self._now(), "event": ext
                    })

        p["preferences"] = list(dict.fromkeys(p["preferences"]))[-10:]
        p["topics"] = list(dict.fromkeys(p["topics"]))[-10:]
        self.long_term["important_events"] = (
            self.long_term["important_events"][-20:]
        )

    def _record_emotion(self, emotion: str, trigger: str) -> None:
        """记录情绪事件。"""
        self.long_term["emotion_history"].append({
            "timestamp": self._now(),
            "emotion": emotion,
            "trigger": trigger[:30],
        })
        self.long_term["emotion_history"] = (
            self.long_term["emotion_history"][-50:]
        )

    def _save(self) -> None:
        """持久化保存到 JSON 文件。"""
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(self.long_term, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[警告] 记忆保存失败: {e}")

    def _load(self) -> None:
        """从 JSON 文件加载记忆。"""
        if not os.path.exists(self.storage_path):
            return
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if "user_profile" in data:
                self.long_term["user_profile"].update(data["user_profile"])
            if "emotion_history" in data:
                self.long_term["emotion_history"] = data["emotion_history"]
            if "important_events" in data:
                self.long_term["important_events"] = data["important_events"]
            if "plan_history" in data:
                self.long_term["plan_history"] = data["plan_history"]
            if "task_preferences" in data:
                self.long_term["task_preferences"] = data["task_preferences"]
        except Exception:
            pass

    # ── 控制方法 ──────────────────────────────────────────────────

    def clear(self) -> None:
        """清空所有记忆。"""
        self.short_term = []
        self.long_term = {
            "user_profile": {"name": "", "preferences": [], "topics": []},
            "emotion_history": [],
            "important_events": [],
            "plan_history": [],
            "task_preferences": {},
        }
        self._save()

    def summary(self) -> str:
        """获取记忆摘要。"""
        p = self.long_term["user_profile"]
        parts = []
        if p.get("name"):
            parts.append(f"称呼：{p['name']}")
        if p.get("preferences"):
            parts.append(f"偏好：{', '.join(p['preferences'])}")
        if p.get("topics"):
            parts.append(f"话题：{', '.join(p['topics'])}")
        parts.append(f"情绪记录：{len(self.long_term.get('emotion_history', []))} 条")
        parts.append(f"重要事件：{len(self.long_term.get('important_events', []))} 条")
        parts.append(f"规划历史：{len(self.long_term.get('plan_history', []))} 条")
        parts.append(f"短期对话：{len(self.short_term)} 轮")
        return "\n".join(parts)

    @staticmethod
    def _now() -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M")
