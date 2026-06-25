"""s10 后端 — Dashboard 路由"""
from fastapi import APIRouter
from schemas.dashboard import DashboardResponse, SystemStatsResponse
from services.dashboard_service import get_dashboard_data, get_system_stats

router = APIRouter()


@router.get("/dashboard", response_model=DashboardResponse)
def api_dashboard():
    """获取 Dashboard 聚合数据。"""
    return DashboardResponse(**get_dashboard_data())


@router.get("/dashboard/stats", response_model=SystemStatsResponse)
def api_dashboard_stats():
    """获取系统监控统计。"""
    return SystemStatsResponse(**get_system_stats())
