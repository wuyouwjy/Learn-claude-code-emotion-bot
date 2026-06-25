"""s10 后端 — Chat 路由"""
from fastapi import APIRouter
from schemas.chat import ChatRequest, ChatResponse, PlanRequest, PlanResponse
from services.chat_service import (
    chat_text,
    chat_with_plan,
    set_persona,
    get_persona_list,
    set_llm_mode,
    get_persona,
)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def api_chat(req: ChatRequest):
    """普通文本对话（兼容 s08/s09）。"""
    if req.mode == "plan":
        result = chat_with_plan(req.message, auto_execute=True)
        return ChatResponse(
            text_response=result["summary"],
            emotion="neutral",
            persona_name=result.get("persona_name", ""),
            modality="text",
            plan=result["plan"],
        )
    return ChatResponse(**chat_text(req.message))


@router.post("/plan", response_model=PlanResponse)
def api_plan(req: PlanRequest):
    """规划式对话。"""
    return PlanResponse(**chat_with_plan(req.task, req.auto_execute))


@router.post("/persona/switch")
def api_persona_switch(data: dict):
    """切换人格。"""
    name = data.get("name", "")
    ok = set_persona(name)
    return {"success": ok, "persona": get_persona()}


@router.get("/persona/list")
def api_persona_list():
    """获取人格列表。"""
    return {"personas": get_persona_list(), "current": get_persona()}


@router.post("/llm/mode")
def api_llm_mode(data: dict):
    """切换 LLM 模式。"""
    mode = data.get("mode", "mock")
    ok = set_llm_mode(mode)
    return {"success": ok, "mode": mode}
