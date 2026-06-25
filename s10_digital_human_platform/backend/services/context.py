"""s10 后端 — 全局服务上下文（单例模式，维护 ChatBot 实例）"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Optional

# 将 s09 的 app 目录加入 Python 路径
_S09_APP = Path(__file__).resolve().parent.parent.parent.parent / "s09_planner_agent" / "app"
if str(_S09_APP) not in sys.path:
    sys.path.insert(0, str(_S09_APP))

# 延迟导入，避免循环依赖
_chatbot_instance: Optional[object] = None
_start_time: float = time.time()
_api_call_count: int = 0


def get_chatbot() -> object:
    """获取全局唯一的 ChatBot 实例。"""
    global _chatbot_instance
    if _chatbot_instance is None:
        from chatbot import ChatBot
        _chatbot_instance = ChatBot(llm_mode="mock", emotion_mode="rule")
    return _chatbot_instance


def get_uptime() -> float:
    """获取系统运行时长（秒）。"""
    return time.time() - _start_time


def increment_api_calls() -> int:
    """增加 API 调用计数并返回当前值。"""
    global _api_call_count
    _api_call_count += 1
    return _api_call_count


def reset_stats() -> None:
    """重置统计数据。"""
    global _api_call_count, _start_time
    _api_call_count = 0
    _start_time = time.time()
