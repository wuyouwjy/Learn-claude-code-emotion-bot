# s10_digital_human_platform — 可视化数字人平台

> 将情感机器人系统升级为完整的前后端分离可视化平台

---

## 1. 本阶段升级内容

### s09 → s10 的跨越

| 维度 | s09（Planner Agent） | s10（Digital Human Platform） |
|------|---------------------|------------------------------|
| **交互方式** | CLI 命令行 | Web 可视化界面 |
| **架构** | 单体 Python 应用 | 前后端分离（FastAPI + React） |
| **聊天** | 终端输入输出 | ChatGPT 风格 Web 聊天界面 |
| **情绪** | 文本规则检测 | ECharts 图表分析（饼图/趋势/柱状图） |
| **记忆** | JSON 文件存储 | 可视化记忆中心（画像/搜索/统计） |
| **规划** | CLI !plan 命令 | Planner 中心（DAG/Steps/Progress） |
| **工具** | 模拟函数调用 | Agent 工具中心（列表/统计/图表） |
| **监控** | 无 | 系统监控中心（API/内存/运行时长） |
| **设置** | CLI 命令 | Web 设置页面（人格/模型/模式） |
| **外观** | 纯文本 | 深色科技蓝主题 Dashboard |

---

## 2. 系统架构图

```text
┌──────────────────────────────────────────────────────────┐
│                    Frontend（React 18）                    │
│  Dashboard │ Chat │ Memory │ Emotion │ Planner │ Tools   │
│     │           │        │         │         │          │
│     └───────────┴────────┴─────────┴─────────┴──────────┘
│                         │ Axios                           │
│                    /api (HTTP)                            │
├──────────────────────────────────────────────────────────┤
│                   Backend（FastAPI）                       │
│  Routers → Services → s09 Agent Modules                  │
│  /api/chat  /api/emotion  /api/memory  /api/planner     │
│  /api/dashboard                                          │
├──────────────────────────────────────────────────────────┤
│              Emotion Agent System（s01-s09）               │
│  Emotion │ Persona │ Memory │ Agent │ Planner │ Multi    │
└──────────────────────────────────────────────────────────┘
```

### 数据流

```text
Browser → React Component → Zustand Store → Axios → FastAPI
                                                        ↓
                                              Service Layer (Python)
                                                        ↓
                                              s09 ChatBot / Agent
                                                        ↓
                                              JSON Response
                                                        ↓
                                              ECharts / Ant Design 渲染
```

---

## 3. 前端模块设计

### 技术栈

- **React 18** — UI 框架
- **TypeScript** — 类型安全
- **Vite** — 构建工具
- **Ant Design 5** — 组件库（深色主题）
- **TailwindCSS** — 工具类样式
- **ECharts 5** — 数据可视化图表
- **Zustand** — 轻量状态管理
- **Axios** — HTTP 客户端（含 Vite 代理）

### 页面结构

| 页面 | 路由 | 核心组件 |
|------|------|---------|
| Dashboard | `/dashboard` | Statistic + Card + List |
| 聊天界面 | `/chat` | Input + Chat Bubble + Side Panel |
| 记忆中心 | `/memory` | Descriptions + Stat Cards + Search |
| 情绪分析 | `/emotion` | ECharts Pie + Line + Bar |
| Planner 中心 | `/planner` | Steps + Progress + DAG Graph |
| Agent 工具 | `/tools` | List + Bar Chart |
| 系统监控 | `/monitor` | Statistic + Radar Chart |
| 设置 | `/settings` | Select + Switch + Radio |

### 状态管理

```
useAppStore:  persona / emotion / llmMode / darkMode
useChatStore: messages[] / loading / addMessage()
```

---

## 4. 后端模块设计

### 架构分层

```text
routers/  → 路由层（HTTP 请求/响应处理）
services/ → 服务层（业务逻辑，封装 s09 模块）
schemas/  → 数据模型（Pydantic BaseModel）
models/   → 预留（SQLAlchemy 持久化）
```

### API 一览

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/chat` | 文本聊天（chat/plan 模式） |
| POST | `/api/plan` | 规划式对话 |
| POST | `/api/persona/switch` | 切换人格 |
| GET | `/api/persona/list` | 获取人格列表 |
| POST | `/api/llm/mode` | 切换 LLM 模式 |
| POST | `/api/emotion/detect` | 情绪检测 |
| GET | `/api/emotion/stats` | 情绪统计 |
| GET | `/api/memory/summary` | 记忆摘要 |
| GET | `/api/memory/search?q=` | 记忆搜索 |
| POST | `/api/memory/clear` | 清空记忆 |
| GET | `/api/planner/status` | Planner 状态 |
| GET | `/api/dashboard` | Dashboard 聚合数据 |
| GET | `/api/dashboard/stats` | 系统监控统计 |

---

## 5. API 设计

### 请求/响应格式

所有请求/响应均为 JSON 格式。使用 Pydantic 进行输入校验。

```python
# Chat 请求
POST /api/chat
{
    "message": "你好",
    "mode": "chat"  # chat | plan
}

# Chat 响应
{
    "text_response": "...",
    "emotion": "neutral",
    "persona_name": "温柔陪伴型",
    "modality": "text",
    "plan": null,
    "timestamp": "2026-06-25T..."
}
```

---

## 6. 数据流设计

```text
1. 用户在 Chat 页面输入文字
2. React → chatStore.addMessage(user)
3. Axios POST /api/chat { message, mode }
4. FastAPI → chat_service.chat_text()
5. s09 ChatBot.chat_text() → Emotion + Persona + Memory + LLM
6. JSON Response → React → 渲染气泡
7. 同时更新右侧情绪/人格面板
```

---

## 7. 部署方案

### 开发环境

```bash
# 后端
cd s10_digital_human_platform/backend
pip install -r requirements.txt
uvicorn app:app --reload --port 8000

# 前端
cd s10_digital_human_platform/frontend
npm install
npm run dev  # → http://localhost:5173
```

### 生产环境

```bash
# 后端
uvicorn app:app --host 0.0.0.0 --port 8000

# 前端
npm run build  # → dist/
# 部署到 Nginx / Vercel / Netlify
```

### Vite 代理

开发时 Vite 自动将 `/api/*` 请求代理到 `http://127.0.0.1:8000`。
