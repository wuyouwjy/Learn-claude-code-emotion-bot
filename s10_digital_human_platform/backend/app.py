"""s10 Digital Human Platform — FastAPI 主应用"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import chat, emotion, memory, planner, dashboard

app = FastAPI(
    title="04EmotionBot — Digital Human Platform",
    description="可视化数字人平台 API — 情感聊天 + 任务规划 + 多模态交互",
    version="1.0.0",
)

# CORS（允许前端开发服务器跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(emotion.router, prefix="/api", tags=["Emotion"])
app.include_router(memory.router, prefix="/api", tags=["Memory"])
app.include_router(planner.router, prefix="/api", tags=["Planner"])
app.include_router(dashboard.router, prefix="/api", tags=["Dashboard"])


@app.get("/")
def root():
    return {"service": "04EmotionBot Digital Human Platform", "version": "1.0.0", "status": "running"}


@app.get("/api/health")
def health():
    return {"status": "ok"}
