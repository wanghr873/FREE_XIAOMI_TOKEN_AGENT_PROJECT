from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pydantic import BaseModel, Field
from config import settings

Base = declarative_base()


class AgentStatus(str, Enum):
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"
    ERROR = "error"


class TaskPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class TaskStatus(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRY = "retry"


class MessageType(str, Enum):
    TASK_ASSIGNMENT = "task_assignment"
    TASK_RESULT = "task_result"
    AGENT_HEARTBEAT = "agent_heartbeat"
    AGENT_REGISTER = "agent_register"
    AGENT_DEREGISTER = "agent_deregister"
    COORDINATION = "coordination"
    RESOURCE_REQUEST = "resource_request"
    RESOURCE_RESPONSE = "resource_response"


# 数据库模型
class AgentDB(Base):
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True)
    agent_id = Column(String(50), unique=True, index=True)
    name = Column(String(100))
    type = Column(String(50))
    status = Column(String(20), default=AgentStatus.IDLE)
    current_task = Column(String(100), nullable=True)
    capabilities = Column(JSON)
    performance_score = Column(Float, default=100.0)
    last_heartbeat = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSON, default={})


class TaskDB(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True)
    task_id = Column(String(50), unique=True, index=True)
    task_type = Column(String(50))
    priority = Column(String(20), default=TaskPriority.NORMAL)
    status = Column(String(20), default=TaskStatus.PENDING)
    assigned_agent = Column(String(50), nullable=True)
    input_data = Column(JSON)
    output_data = Column(JSON, nullable=True)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    timeout_at = Column(DateTime, nullable=True)


class CollaborationLog(Base):
    __tablename__ = "collaboration_logs"
    
    id = Column(Integer, primary_key=True)
    collaboration_id = Column(String(50), index=True)
    agents_involved = Column(JSON)
    task_id = Column(String(50))
    messages = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


# Pydantic模型
class AgentInfo(BaseModel):
    agent_id: str
    name: str
    type: str
    status: AgentStatus = AgentStatus.IDLE
    capabilities: List[str] = []
    performance_score: float = 100.0


class Task(BaseModel):
    task_id: str
    task_type: str
    priority: TaskPriority = TaskPriority.NORMAL
    input_data: Dict[str, Any]
    timeout: int = 300
    required_capabilities: List[str] = []


class TaskResult(BaseModel):
    task_id: str
    agent_id: str
    success: bool
    output_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    execution_time: float


class Message(BaseModel):
    message_id: str
    message_type: MessageType
    sender: str
    receiver: Optional[str] = None
    content: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    correlation_id: Optional[str] = None


# 数据库引擎和会话
engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库"""
    Base.metadata.create_all(bind=engine)
