from fastapi import APIRouter, Depends
from app.models import CollaborationRequest, CollaborationResponse
from app.services.collaboration_manager import CollaborationManager

router = APIRouter(prefix="/collaborations", tags=["Collaborations"])


def get_collaboration_manager():
    """获取协作管理器实例"""
    from app.main import collaboration_manager
    return collaboration_manager


@router.post("", response_model=CollaborationResponse)
async def create_collaboration(
    request: CollaborationRequest,
    manager: CollaborationManager = Depends(get_collaboration_manager)
):
    """创建协作任务"""
    from app.models import Task, TaskPriority
    from app.utils import generate_task_id
    
    task_id = generate_task_id()
    task = Task(
        task_id=task_id,
        task_type=request.task_request.task_type,
        priority=request.task_request.priority,
        input_data=request.task_request.input_data,
        timeout=request.task_request.timeout,
        required_capabilities=request.task_request.required_capabilities
    )
    
    collaboration_id = await manager.create_collaboration(task, request.agents)
    
    return CollaborationResponse(
        collaboration_id=collaboration_id,
        task_id=task_id,
        status="created"
    )


@router.get("")
async def list_collaborations(manager: CollaborationManager = Depends(get_collaboration_manager)):
    """列出活跃协作"""
    collaborations = manager.get_active_collaborations()
    return {
        "collaborations": collaborations,
        "total": len(collaborations)
    }
