from fastapi import APIRouter, Depends
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import TaskDB, AgentDB
from app.core.database import get_db
from app.services.message_bus import MessageBus

router = APIRouter(tags=["System"])


def get_message_bus():
    """获取消息总线实例"""
    from app.main import message_bus
    return message_bus


@router.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


@router.get("/stats")
async def get_system_stats(
    db: Session = Depends(get_db),
    message_bus: MessageBus = Depends(get_message_bus)
):
    """获取系统统计信息"""
    total_tasks = db.query(TaskDB).count()
    pending_tasks = db.query(TaskDB).filter(TaskDB.status == "pending").count()
    running_tasks = db.query(TaskDB).filter(TaskDB.status == "running").count()
    completed_tasks = db.query(TaskDB).filter(TaskDB.status == "completed").count()
    failed_tasks = db.query(TaskDB).filter(TaskDB.status == "failed").count()
    
    total_agents = db.query(AgentDB).count()
    active_agents = db.query(AgentDB).filter(AgentDB.status != "offline").count()
    
    queue_size = await message_bus.get_queue_size() if message_bus else 0
    
    return {
        "tasks": {
            "total": total_tasks,
            "pending": pending_tasks,
            "running": running_tasks,
            "completed": completed_tasks,
            "failed": failed_tasks
        },
        "agents": {
            "total": total_agents,
            "active": active_agents
        },
        "queue_size": queue_size
    }
