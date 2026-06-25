"""s10 后端 — Memory 路由"""
from fastapi import APIRouter
from schemas.memory import MemorySummaryResponse, MemoryClearResponse
from services.memory_service import get_memory_summary, search_memory, clear_memory

router = APIRouter()


@router.get("/memory/summary", response_model=MemorySummaryResponse)
def api_memory_summary():
    """获取记忆摘要。"""
    return MemorySummaryResponse(**get_memory_summary())


@router.get("/memory/search")
def api_memory_search(q: str = ""):
    """搜索记忆。"""
    return search_memory(q)


@router.post("/memory/clear", response_model=MemoryClearResponse)
def api_memory_clear():
    """清空记忆。"""
    return MemoryClearResponse(**clear_memory())
