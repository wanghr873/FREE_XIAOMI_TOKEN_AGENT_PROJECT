import asyncio
import uuid
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
from abc import ABC, abstractmethod
from loguru import logger

from app.models import AgentStatus, MessageType, Message, TaskResult
from app.core.config import settings


class BaseAgent(ABC):
    """Agent基类"""
    
    def __init__(self, agent_id: str, name: str, agent_type: str, 
                 message_bus, capabilities: List[str] = None):
        self.agent_id = agent_id
        self.name = name
        self.agent_type = agent_type
        self.message_bus = message_bus
        self.capabilities = capabilities or []
        self.status = AgentStatus.IDLE
        self.current_task = None
        self.performance_score = 100.0
        self.metadata = {}
        
    async def start(self):
        """启动Agent"""
        await self.register()
        asyncio.create_task(self.heartbeat_loop())
        asyncio.create_task(self.message_listener())
        logger.info(f"Agent {self.agent_id} started successfully")
        
    async def register(self):
        """向系统注册Agent"""
        msg = Message(
            message_id=str(uuid.uuid4()),
            message_type=MessageType.AGENT_REGISTER,
            sender=self.agent_id,
            content={
                "name": self.name,
                "type": self.agent_type,
                "capabilities": self.capabilities,
                "metadata": self.metadata
            }
        )
        await self.message_bus.publish("agent_registry", msg)
        
    async def heartbeat_loop(self):
        """心跳循环"""
        while True:
            await asyncio.sleep(settings.HEARTBEAT_INTERVAL)
            msg = Message(
                message_id=str(uuid.uuid4()),
                message_type=MessageType.AGENT_HEARTBEAT,
                sender=self.agent_id,
                content={
                    "status": self.status,
                    "current_task": self.current_task,
                    "performance_score": self.performance_score
                }
            )
            await self.message_bus.publish("agent_heartbeat", msg)
            
    async def message_listener(self):
        """监听消息"""
        await self.message_bus.subscribe(f"agent_{self.agent_id}", self.handle_message)
        
    async def handle_message(self, message: Message):
        """处理接收到的消息"""
        if message.message_type == MessageType.TASK_ASSIGNMENT:
            await self.execute_task(message.content["task"])
        elif message.message_type == MessageType.COORDINATION:
            await self.handle_coordination(message)
        elif message.message_type == MessageType.RESOURCE_REQUEST:
            await self.handle_resource_request(message)
            
    @abstractmethod
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        """执行任务 - 子类实现"""
        pass
        
    async def handle_coordination(self, message: Message):
        """处理协同消息"""
        logger.info(f"Agent {self.agent_id} received coordination message: {message.content}")
        
    async def handle_resource_request(self, message: Message):
        """处理资源请求"""
        response = Message(
            message_id=str(uuid.uuid4()),
            message_type=MessageType.RESOURCE_RESPONSE,
            sender=self.agent_id,
            receiver=message.sender,
            content={
                "available": True,
                "resources": self.get_available_resources()
            },
            correlation_id=message.message_id
        )
        await self.message_bus.send_to_agent(message.sender, response)
        
    def get_available_resources(self) -> Dict[str, Any]:
        """获取可用资源"""
        return {
            "cpu_usage": 0.5,
            "memory_usage": 0.3,
            "current_tasks": 1 if self.current_task else 0
        }
        
    async def send_result(self, task_id: str, result: TaskResult):
        """发送任务结果"""
        msg = Message(
            message_id=str(uuid.uuid4()),
            message_type=MessageType.TASK_RESULT,
            sender=self.agent_id,
            content=result.dict()
        )
        await self.message_bus.publish("task_results", msg)
