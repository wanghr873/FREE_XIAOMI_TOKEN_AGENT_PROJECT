from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from app.core.database import Base


class AgentDB(Base):
    """Agent数据库模型"""
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True)
    agent_id = Column(String(50), unique=True, index=True)
    name = Column(String(100))
    type = Column(String(50))
    status = Column(String(20), default="idle")
    current_task = Column(String(100), nullable=True)
    capabilities = Column(JSON)
    performance_score = Column(Float, default=100.0)
    last_heartbeat = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    agent_metadata = Column("metadata", JSON, default={})


class TaskDB(Base):
    """任务数据库模型"""
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True)
    task_id = Column(String(50), unique=True, index=True)
    task_type = Column(String(50))
    priority = Column(String(20), default="normal")
    status = Column(String(20), default="pending")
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
    """协作日志数据库模型"""
    __tablename__ = "collaboration_logs"
    
    id = Column(Integer, primary_key=True)
    collaboration_id = Column(String(50), index=True)
    agents_involved = Column(JSON)
    task_id = Column(String(50))
    messages = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
