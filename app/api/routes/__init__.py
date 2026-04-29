"""
API路由模块
"""
from .tasks import router as tasks_router
from .agents import router as agents_router
from .collaborations import router as collaborations_router
from .system import router as system_router

__all__ = [
    "tasks_router",
    "agents_router",
    "collaborations_router",
    "system_router",
]
