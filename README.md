# 04EmotionBot — 情感聊天机器人

一个渐进式构建的 AI 情感聊天机器人项目，从最简 CLI 规则机器人逐步演进到多模态情感 Agent 系统。

## 技术路线

```text
s01 → rule-based         （规则匹配）
s02 → llm chatbot         （大模型对话）
s03 → emotion-aware       （7 种情绪感知）
s04 → persona system      （3 种人设）
s05 → memory system       （长期记忆）
s06 → agent system        （工具调用）
s07 → proactive agent     （主动陪伴）
s08 → multimodal agent    （多模态情感）⭐
s09 → planner agent       （自主规划）⭐⭐
s10 → digital human       （数字人平台）⭐⭐⭐
```

## 当前进度

- [x] s01 — 规则 ✅ | s02 — LLM ✅ | s03 — 情感 ✅ | s04 — 人格 ✅
- [x] s05 — 记忆 ✅ | s06 — Agent ✅ | s07 — 主动 ✅
- [x] **s08 — 多模态情感** ✅
  - 语音输入（STT mock） + 语音输出（TTS mock）
  - 图像情绪检测（5 种视觉情感）
  - MultimodalManager 统一调度
  - 预留 Whisper/Edge-TTS/DeepFace 扩展接口
- [x] **s09 — 自主规划** ✅
  - Planner 任务拆解 + 计划生成
  - TaskManager 任务状态管理
  - WorkflowEngine 工作流执行
  - Plan Revision 动态计划修订
- [x] **s10 — 数字人平台** ✅
  - FastAPI + React 前后端分离
  - 8 个可视化页面（Dashboard/聊天/记忆/情绪/规划/工具/监控/设置）
  - ECharts 数据图表 + Ant Design 深色科技蓝主题
  - 支持文本对话、任务规划、情绪分析、记忆管理
- [ ] s11 — 具身智能 | s12 — 多智能体

## 快速开始

```bash
pip install -r requirements.txt

python s01_cli_chatbot/app/main.py           # 规则
python s02_llm_chatbot/app/main.py           # LLM
python s03_emotion_chatbot/app/main.py       # 情感
python s04_persona_chatbot/app/main.py       # 人格
python s05_memory_chatbot/app/main.py        # 记忆
python s06_agent_chatbot/app/main.py         # Agent
python s07_proactive_chatbot/app/main.py     # 主动陪伴
python s08_multimodal_emotional_agent/app/main.py  # 多模态
python s09_planner_agent/app/main.py               # 自主规划

# Web 平台（s10）
cd s10_digital_human_platform/backend && uvicorn app:app --reload --port 8000
cd s10_digital_human_platform/frontend && npm install && npm run dev

# 全部测试
pytest s01*/tests ... s09*/tests -q
```

## 环境

- Python 3.11+
- （可选）anthropic SDK + DeepSeek API Key
