"""
s06_agent_chatbot — Search Tool

模拟搜索工具（不接入真实 API）。
使用内置知识库返回相关结果，用于演示 Agent 的搜索能力。
"""

import re
from typing import Optional


class SearchTool:
    """模拟搜索引擎。

    使用预置的知识库匹配查询关键词，返回模拟结果。
    未来可替换为真实 API（Bing / Google / Tavily 等）。
    """

    name: str = "search"
    description: str = "搜索工具：查询知识信息，如 '搜索什么是情感AI'、'查一下Python是什么'"

    # ── 内置知识库 ──────────────────────────────────────────────
    KNOWLEDGE_BASE: dict[str, str] = {
        "情感ai": "情感AI（Affective Computing，情感计算）是人工智能的一个分支，"
                  "研究如何让机器识别、理解、表达和响应人类情感。"
                  "它结合了计算机视觉、语音分析、自然语言处理和心理学等多个领域。"
                  "应用场景包括：心理健康监测、智能客服、教育辅助、情感陪伴机器人等。",
        "情感计算": "情感计算（Affective Computing）由 Rosalind Picard 于 1995 年提出。"
                   "核心目标是赋予计算机感知和理解人类情感的能力。"
                   "包括情感识别、情感生成、情感调节三大方向。",
        "python": "Python 是一种广泛使用的高级编程语言，由 Guido van Rossum 创建。"
                  "语法简洁、易读易学，支持面向对象、函数式等多种编程范式。"
                  "在 AI 和数据科学领域尤其流行，拥有 TensorFlow、PyTorch 等丰富框架。",
        "深度学习": "深度学习（Deep Learning）是机器学习的一个子集，使用多层神经网络"
                   "从大量数据中学习特征表示。已经在图像识别、语音识别、自然语言处理等领域"
                   "取得了突破性进展。主要框架包括 PyTorch、TensorFlow 等。",
        "大模型": "大语言模型（LLM，Large Language Model）是基于 Transformer 架构的"
                 "大规模预训练语言模型。代表包括 GPT-4、Claude、DeepSeek、文心一言等。"
                 "具有强大的文本理解和生成能力，可以通过 prompt engineering 适应各种任务。",
        "agent": "AI Agent（智能体）是能够感知环境、做出决策并执行动作的自主系统。"
                 "在 LLM 时代，Agent 通常指具备工具调用、记忆管理和任务规划能力的语言模型应用。"
                 "核心组件包括：推理引擎、工具集、记忆系统、规划器。",
        "langchain": "LangChain 是一个用于构建 LLM 应用的框架，提供了 Chains、Agents、"
                     "Tools、Memory 等抽象。它简化了 LLM 与外部数据源和工具的集成。",
    }

    # ── 触发关键词（中文 + 英文）────────────────────────────────
    TRIGGER_KEYWORDS: list[str] = [
        "搜索", "查找", "查一下", "查查", "帮我查",
        "什么是", "什么叫", "什么是", "搜索一下",
        "search", "find", "look up", "what is",
    ]

    @classmethod
    def match(cls, text: str) -> bool:
        """判断用户输入是否应触发搜索。

        Args:
            text: 用户输入文本。

        Returns:
            bool: 是否匹配搜索意图。
        """
        text_lower = text.lower()
        return any(kw in text_lower for kw in cls.TRIGGER_KEYWORDS)

    @classmethod
    def extract_query(cls, text: str) -> str:
        """从用户输入中提取搜索关键词。

        Args:
            text: 用户输入文本。

        Returns:
            str: 提取出的搜索关键词。
        """
        # 去除触发关键词，保留查询内容
        query = text
        for kw in sorted(cls.TRIGGER_KEYWORDS, key=len, reverse=True):
            # 移除触发词
            query = re.sub(re.escape(kw), '', query, flags=re.IGNORECASE)
        # 清理多余标点和空格
        query = re.sub(r'[？?！!，,。.、\s]+', ' ', query).strip()
        return query if query else text

    @classmethod
    def execute(cls, query: str) -> str:
        """执行搜索并返回结果。

        先在预置知识库中匹配，未命中则返回通用提示。

        Args:
            query: 搜索关键词。

        Returns:
            str: 搜索结果。
        """
        query_lower = query.lower().strip()

        # ── 精确匹配 ──────────────────────────────────────────
        for key, answer in cls.KNOWLEDGE_BASE.items():
            if key in query_lower:
                return f"🔍 搜索结果（{key}）：\n{answer}"

        # ── 部分匹配 ──────────────────────────────────────────
        best_match: Optional[str] = None
        best_score: int = 0
        for key, answer in cls.KNOWLEDGE_BASE.items():
            # 计算关键词重叠度
            key_words = set(key.split())
            query_words = set(query_lower.split())
            overlap = len(key_words & query_words)
            if overlap > best_score:
                best_score = overlap
                best_match = answer

        if best_match and best_score > 0:
            return f"🔍 搜索结果（相关）：\n{best_match}"

        # ── 未命中 ────────────────────────────────────────────
        return (
            f"🔍 搜索结果：\n"
            f"关于「{query}」，当前知识库中暂无详细记录。\n"
            f"建议尝试搜索：情感AI、Python、深度学习、大模型、Agent、LangChain"
        )
