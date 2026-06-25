"""s10 后端 — Planner 路由"""
from fastapi import APIRouter
from schemas.planner import PlannerStatusResponse
from services.planner_service import get_planner_status

router = APIRouter()


@router.get("/planner/status", response_model=PlannerStatusResponse)
def api_planner_status():
    """获取规划引擎状态。"""
    return PlannerStatusResponse(**get_planner_status())
