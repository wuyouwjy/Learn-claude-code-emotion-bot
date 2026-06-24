"""
s07_proactive_chatbot — Search Tool（模拟搜索）
"""

import re


class SearchTool:
    name = "search"
    description = "搜索工具：查询知识信息"

    KNOWLEDGE_BASE = {
        "情感ai": "情感AI（Affective Computing）是人工智能分支，研究如何让机器识别、理解、表达和响应人类情感。"
                  "结合计算机视觉、语音分析、NLP 和心理学，应用于心理健康、智能客服、教育、情感陪伴等。",
        "python": "Python 是一种高级编程语言，由 Guido van Rossum 创建。语法简洁，在 AI 和数据科学领域尤其流行。",
        "深度学习": "深度学习使用多层神经网络从大量数据中学习特征，在图像、语音、NLP 等领域取得突破。",
        "大模型": "大语言模型（LLM）基于 Transformer 架构的大规模预训练模型，如 GPT-4、Claude、DeepSeek 等。",
        "agent": "AI Agent 是能感知环境、做出决策并执行动作的自主系统，核心包括推理引擎、工具集、记忆系统、规划器。",
    }

    TRIGGER_KEYWORDS = ["搜索", "查找", "查一下", "查查", "帮我查", "什么是", "什么叫",
                        "search", "find", "look up", "what is"]

    @classmethod
    def match(cls, text: str) -> bool:
        return any(kw in text.lower() for kw in cls.TRIGGER_KEYWORDS)

    @classmethod
    def extract_query(cls, text: str) -> str:
        q = text
        for kw in sorted(cls.TRIGGER_KEYWORDS, key=len, reverse=True):
            q = re.sub(re.escape(kw), '', q, flags=re.IGNORECASE)
        return re.sub(r'[？?！!，,。.、\s]+', ' ', q).strip() or text

    @classmethod
    def execute(cls, query: str) -> str:
        q = query.lower().strip()
        for key, ans in cls.KNOWLEDGE_BASE.items():
            if key in q: return f"🔍 {key}：\n{ans}"
        # 部分匹配
        for key, ans in cls.KNOWLEDGE_BASE.items():
            if any(w in q for w in key.split()):
                return f"🔍 相关：\n{ans}"
        return f"🔍 关于「{query}」，当前知识库中暂无详细记录。"
