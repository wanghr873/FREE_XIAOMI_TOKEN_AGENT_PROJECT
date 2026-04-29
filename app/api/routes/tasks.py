from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
from loguru import logger

from app.models import TaskDB, TaskStatus, TaskCreateRequest, TaskResponse
from app.core.database import get_db
from app.services.task_scheduler import TaskScheduler
from app.utils import generate_task_id

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def get_task_scheduler():
    """获取任务调度器实例(从全局状态)"""
    from app.main import task_scheduler
    return task_scheduler


@router.post("", response_model=dict)
async def create_task(
    request: TaskCreateRequest,
    scheduler: TaskScheduler = Depends(get_task_scheduler)
):
    """创建新任务"""
    task_id = generate_task_id()
    
    from app.models import Task, TaskPriority
    task = Task(
        task_id=task_id,
        task_type=request.task_type,
        priority=request.priority,
        input_data=request.input_data,
        timeout=request.timeout,
        required_capabilities=request.required_capabilities
    )
    
    await scheduler.submit_task(task)
    
    return {
        "task_id": task_id,
        "status": "submitted",
        "message": "Task created successfully"
    }


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str, db: Session = Depends(get_db)):
    """获取任务状态"""
    task_db = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
    if not task_db:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return TaskResponse(
        task_id=task_db.task_id,
        task_type=task_db.task_type,
        priority=task_db.priority,
        status=task_db.status,
        assigned_agent=task_db.assigned_agent,
        created_at=task_db.created_at.isoformat() if task_db.created_at else None,
        started_at=task_db.started_at.isoformat() if task_db.started_at else None,
        completed_at=task_db.completed_at.isoformat() if task_db.completed_at else None,
        output_data=task_db.output_data
    )


@router.get("")
async def list_tasks(
    status: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """列出任务"""
    query = db.query(TaskDB)
    if status:
        query = query.filter(TaskDB.status == status)
    
    tasks = query.order_by(TaskDB.created_at.desc()).limit(limit).all()
    
    return {
        "tasks": [
            {
                "task_id": t.task_id,
                "task_type": t.task_type,
                "priority": t.priority,
                "status": t.status,
                "created_at": t.created_at.isoformat() if t.created_at else None
            }
            for t in tasks
        ],
        "total": len(tasks)
    }
