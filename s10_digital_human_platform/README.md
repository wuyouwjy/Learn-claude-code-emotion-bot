# s10 — 可视化数字人平台（Digital Human Platform）

将情感机器人升级为完整的前后端分离 Web 可视化平台。

## 核心能力

- ✅ **ChatGPT 风格聊天界面** — 文本/规划双模式，实时情绪/人格面板
- ✅ **Dashboard** — 系统状态、能力卡片、工具统计一览
- ✅ **记忆中心** — 用户画像、记忆统计、关键词搜索
- ✅ **情绪分析** — ECharts 饼图/趋势图/柱状图
- ✅ **Planner 中心** — 任务步骤、进度条、Workflow DAG 图
- ✅ **Agent 工具中心** — 工具列表、调用统计
- ✅ **系统监控** — API 调用、内存、运行时长、雷达图
- ✅ **设置中心** — 人格切换、模型切换、主动模式开关

## 技术栈

| 层 | 技术 |
|----|------|
| 后端 | FastAPI + Pydantic |
| 前端 | React 18 + TypeScript + Vite |
| UI | Ant Design 5 + TailwindCSS |
| 图表 | ECharts 5 |
| 状态 | Zustand |
| HTTP | Axios |

## 快速开始

```bash
# 1. 启动后端
cd s10_digital_human_platform/backend
pip install -r requirements.txt
uvicorn app:app --reload --port 8000

# 2. 启动前端（新终端）
cd s10_digital_human_platform/frontend
npm install
npm run dev

# 3. 打开浏览器
# http://localhost:5173
```

## 页面预览

- `http://localhost:5173/dashboard` — Dashboard 首页
- `http://localhost:5173/chat` — 聊天界面
- `http://localhost:5173/memory` — 记忆中心
- `http://localhost:5173/emotion` — 情绪分析
- `http://localhost:5173/planner` — Planner 中心
- `http://localhost:5173/tools` — Agent 工具
- `http://localhost:5173/monitor` — 系统监控
- `http://localhost:5173/settings` — 设置中心
