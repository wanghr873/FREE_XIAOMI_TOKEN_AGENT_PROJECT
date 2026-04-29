import asyncio
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime
from loguru import logger
from sqlalchemy.orm import Session

from app.models import (
    CollaborationLog, Message, MessageType, Task, TaskPriority
)
from app.core.database import SessionLocal
from app.core.config import settings


class CollaborationManager:
    """协同管理器 - 管理多Agent协作"""
    
    def __init__(self, message_bus, task_scheduler):
        self.message_bus = message_bus
        self.task_scheduler = task_scheduler
        self.active_collaborations: Dict[str, Dict] = {}
        
    async def create_collaboration(self, task: Task, agents: List[str]) -> str:
        """创建协作任务"""
        collaboration_id = str(uuid.uuid4())
        
        collaboration_info = {
            "collaboration_id": collaboration_id,
            "task": task,
            "agents": agents,
            "status": "active",
            "created_at": datetime.utcnow(),
            "messages": []
        }
        
        self.active_collaborations[collaboration_id] = collaboration_info
        
        # 保存协作日志
        db = SessionLocal()
        try:
            collab_log = CollaborationLog(
                collaboration_id=collaboration_id,
                agents_involved=agents,
                task_id=task.task_id,
                messages=[]
            )
            db.add(collab_log)
            db.commit()
        finally:
            db.close()
        
        logger.info(f"Collaboration {collaboration_id} created with {len(agents)} agents")
        
        # 通知所有参与的Agent
        await self._notify_agents(collaboration_id, agents, task)
        
        return collaboration_id
    
    async def _notify_agents(self, collaboration_id: str, agents: List[str], task: Task):
        """通知参与协作的Agent"""
        coordination_msg = Message(
            message_id=str(uuid.uuid4()),
            message_type=MessageType.COORDINATION,
            sender="coordinator",
            content={
                "collaboration_id": collaboration_id,
                "task": task.dict(),
                "participants": agents,
                "role": "participant"
            }
        )
        
        for agent_id in agents:
            await self.message_bus.send_to_agent(agent_id, coordination_msg)
            logger.debug(f"Notified agent {agent_id} about collaboration {collaboration_id}")
    
    async def add_message(self, collaboration_id: str, message: Message):
        """添加协作消息"""
        if collaboration_id in self.active_collaborations:
            self.active_collaborations[collaboration_id]["messages"].append(message.dict())
            
            # 更新数据库
            db = SessionLocal()
            try:
                collab_log = db.query(CollaborationLog).filter(
                    CollaborationLog.collaboration_id == collaboration_id
                ).first()
                if collab_log:
                    collab_log.messages = self.active_collaborations[collaboration_id]["messages"]
                    db.commit()
            finally:
                db.close()
    
    async def complete_collaboration(self, collaboration_id: str, success: bool = True):
        """完成协作"""
        if collaboration_id in self.active_collaborations:
            self.active_collaborations[collaboration_id]["status"] = "completed"
            self.active_collaborations[collaboration_id]["completed_at"] = datetime.utcnow()
            
            logger.info(f"Collaboration {collaboration_id} completed with success={success}")
            
            # 清理
            del self.active_collaborations[collaboration_id]
    
    async def request_resource(self, requester_id: str, resource_type: str, 
                              required_agents: List[str] = None) -> Dict:
        """请求资源"""
        msg = Message(
            message_id=str(uuid.uuid4()),
            message_type=MessageType.RESOURCE_REQUEST,
            sender=requester_id,
            content={
                "resource_type": resource_type,
                "required_agents": required_agents
            }
        )
        
        if required_agents:
            # 发送给特定Agent
            for agent_id in required_agents:
                await self.message_bus.send_to_agent(agent_id, msg)
        else:
            # 广播给所有Agent
            await self.message_bus.publish("resource_requests", msg)
        
        # 等待响应(简化实现)
        await asyncio.sleep(1)
        
        return {"status": "requested", "request_id": msg.message_id}
    
    async def handle_coordination_message(self, message: Message):
        """处理协调消息"""
        content = message.content
        collaboration_id = content.get("collaboration_id")
        
        if collaboration_id and collaboration_id in self.active_collaborations:
            await self.add_message(collaboration_id, message)
            
            # 检查是否可以完成协作
            await self._check_collaboration_completion(collaboration_id)
    
    async def _check_collaboration_completion(self, collaboration_id: str):
        """检查协作是否可以完成"""
        # 简化的完成检查逻辑
        # 实际应用中可能需要更复杂的条件判断
        pass
    
    def get_active_collaborations(self) -> List[Dict]:
        """获取活跃协作列表"""
        return list(self.active_collaborations.values())
    
    def get_collaboration_status(self, collaboration_id: str) -> Optional[Dict]:
        """获取协作状态"""
        return self.active_collaborations.get(collaboration_id)
