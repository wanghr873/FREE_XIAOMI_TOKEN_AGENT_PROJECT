import asyncio
import uuid
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
from abc import ABC, abstractmethod
from loguru import logger
import json

from models import (
    AgentStatus, TaskPriority, TaskStatus, MessageType,
    Message, TaskResult, Task
)
from config import settings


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


# 具体Agent实现
class DataCollectionAgent(BaseAgent):
    """数据采集Agent"""
    
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "data_collector", message_bus, 
                        ["data_collection", "web_scraping", "api_integration"])
        
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        start_time = time.time()
        try:
            # 模拟数据采集
            logger.info(f"DataCollector {self.agent_id} collecting data for task {task['task_id']}")
            await asyncio.sleep(2)  # 模拟工作
            
            data = {
                "collected_data": f"Sample data for {task['input_data'].get('source', 'unknown')}",
                "timestamp": datetime.utcnow().isoformat(),
                "data_source": task['input_data'].get('source', 'web')
            }
            
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=True,
                output_data=data,
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result
        except Exception as e:
            logger.error(f"DataCollection failed: {e}")
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=False,
                error_message=str(e),
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result


class DataProcessingAgent(BaseAgent):
    """数据处理Agent"""
    
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "data_processor", message_bus,
                        ["data_processing", "data_cleaning", "data_analysis", "ml_inference"])
        
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        start_time = time.time()
        try:
            logger.info(f"DataProcessor {self.agent_id} processing task {task['task_id']}")
            await asyncio.sleep(3)  # 模拟处理
            
            processed_data = {
                "processed_data": task['input_data'].get('data', {}),
                "processing_type": task['input_data'].get('operation', 'clean'),
                "quality_score": 0.95
            }
            
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=True,
                output_data=processed_data,
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result
        except Exception as e:
            logger.error(f"DataProcessing failed: {e}")
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=False,
                error_message=str(e),
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result


class AnalysisAgent(BaseAgent):
    """数据分析Agent"""
    
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "analyst", message_bus,
                        ["data_analysis", "statistics", "visualization", "reporting"])
        
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        start_time = time.time()
        try:
            logger.info(f"Analyst {self.agent_id} analyzing task {task['task_id']}")
            await asyncio.sleep(4)  # 模拟分析
            
            analysis_result = {
                "summary": "Analysis completed successfully",
                "insights": ["Key finding 1", "Key finding 2"],
                "confidence": 0.92,
                "recommendations": ["Recommendation 1"]
            }
            
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=True,
                output_data=analysis_result,
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=False,
                error_message=str(e),
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result


class CoordinatorAgent(BaseAgent):
    """协调Agent - 负责任务分解和协调"""
    
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "coordinator", message_bus,
                        ["task_decomposition", "coordination", "orchestration"])
        
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        start_time = time.time()
        try:
            logger.info(f"Coordinator {self.agent_id} coordinating task {task['task_id']}")
            
            # 任务分解逻辑
            subtasks = self.decompose_task(task)
            
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=True,
                output_data={"subtasks": subtasks},
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result
        except Exception as e:
            logger.error(f"Coordination failed: {e}")
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=False,
                error_message=str(e),
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result
    
    def decompose_task(self, task: Dict[str, Any]) -> List[Dict]:
        """分解复杂任务为子任务"""
        # 简化的任务分解逻辑
        return [
            {"task_type": "data_collection", "priority": "high"},
            {"task_type": "data_processing", "priority": "normal"},
            {"task_type": "analysis", "priority": "normal"}
        ]


class NotificationAgent(BaseAgent):
    """通知Agent - 负责发送通知和报告"""
    
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "notifier", message_bus,
                        ["notification", "reporting", "alerting"])
        
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        start_time = time.time()
        try:
            logger.info(f"Notifier {self.agent_id} sending notification for task {task['task_id']}")
            await asyncio.sleep(1)
            
            notification_result = {
                "sent": True,
                "recipients": task['input_data'].get('recipients', []),
                "message": task['input_data'].get('message', '')
            }
            
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=True,
                output_data=notification_result,
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result
        except Exception as e:
            logger.error(f"Notification failed: {e}")
            result = TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=False,
                error_message=str(e),
                execution_time=time.time() - start_time
            )
            await self.send_result(task['task_id'], result)
            return result
