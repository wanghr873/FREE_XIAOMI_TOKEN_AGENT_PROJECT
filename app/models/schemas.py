from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from app.models.enums import AgentStatus, TaskPriority, TaskStatus, MessageType


# 基础Schema
class AgentInfo(BaseModel):
    """Agent信息"""
    agent_id: str
    name: str
    type: str
    status: AgentStatus = AgentStatus.IDLE
    capabilities: List[str] = []
    performance_score: float = 100.0


class Task(BaseModel):
    """任务模型"""
    task_id: str
    task_type: str
    priority: TaskPriority = TaskPriority.NORMAL
    input_data: Dict[str, Any]
    timeout: int = 300
    required_capabilities: List[str] = []


class TaskResult(BaseModel):
    """任务结果"""
    task_id: str
    agent_id: str
    success: bool
    output_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    execution_time: float


class Message(BaseModel):
    """消息模型"""
    message_id: str
    message_type: MessageType
    sender: str
    receiver: Optional[str] = None
    content: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    correlation_id: Optional[str] = None


# API请求/响应Schema
class TaskCreateRequest(BaseModel):
    """创建任务请求"""
    task_type: str
    priority: TaskPriority = TaskPriority.NORMAL
    input_data: Dict[str, Any]
    timeout: int = 300
    required_capabilities: List[str] = []


class TaskResponse(BaseModel):
    """任务响应"""
    task_id: str
    task_type: str
    priority: str
    status: str
    assigned_agent: Optional[str] = None
    created_at: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    output_data: Optional[Dict[str, Any]] = None


class AgentResponse(BaseModel):
    """Agent响应"""
    agent_id: str
    name: str
    type: str
    status: str
    current_task: Optional[str] = None
    capabilities: List[str]
    performance_score: float
    last_heartbeat: Optional[str] = None
    metadata: Optional[Dict] = None


class CollaborationRequest(BaseModel):
    """创建协作请求"""
    task_request: TaskCreateRequest
    agents: List[str]


class CollaborationResponse(BaseModel):
    """协作响应"""
    collaboration_id: str
    task_id: str
    status: str


class SystemStats(BaseModel):
    """系统统计"""
    tasks: Dict[str, int]
    agents: Dict[str, int]
    queue_size: int
