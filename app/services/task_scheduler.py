import asyncio
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from loguru import logger
from sqlalchemy.orm import Session

from app.models import (
    Task, TaskDB, TaskStatus, TaskPriority, AgentStatus,
    AgentDB, Message, MessageType
)
from app.core.database import SessionLocal
from app.core.config import settings


class TaskScheduler:
    """任务调度器 - 负责任务分配和调度"""
    
    def __init__(self, message_bus):
        self.message_bus = message_bus
        self.pending_tasks: Dict[str, Task] = {}
        self.running_tasks: Dict[str, str] = {}  # task_id -> agent_id
        self.agent_registry: Dict[str, Dict] = {}  # agent_id -> agent_info
        
    async def submit_task(self, task: Task) -> str:
        """提交新任务"""
        try:
            # 保存任务到数据库
            db = SessionLocal()
            try:
                task_db = TaskDB(
                    task_id=task.task_id,
                    task_type=task.task_type,
                    priority=task.priority.value,
                    status=TaskStatus.PENDING.value,
                    input_data=task.input_data,
                    timeout_at=datetime.utcnow() + timedelta(seconds=task.timeout)
                )
                db.add(task_db)
                db.commit()
                logger.info(f"Task {task.task_id} submitted successfully")
            finally:
                db.close()
            
            # 添加到待处理队列
            self.pending_tasks[task.task_id] = task
            
            # 尝试立即分配
            await self._assign_task(task)
            
            return task.task_id
        except Exception as e:
            logger.error(f"Failed to submit task: {e}")
            raise
    
    async def _assign_task(self, task: Task):
        """分配任务给合适的Agent"""
        try:
            # 查找合适的Agent
            suitable_agent = await self._find_suitable_agent(task)
            
            if suitable_agent:
                # 更新任务状态
                self.running_tasks[task.task_id] = suitable_agent
                del self.pending_tasks[task.task_id]
                
                # 更新数据库
                db = SessionLocal()
                try:
                    task_db = db.query(TaskDB).filter(TaskDB.task_id == task.task_id).first()
                    if task_db:
                        task_db.status = TaskStatus.ASSIGNED.value
                        task_db.assigned_agent = suitable_agent
                        task_db.started_at = datetime.utcnow()
                        db.commit()
                finally:
                    db.close()
                
                # 发送任务分配消息
                assignment_msg = Message(
                    message_id=str(uuid.uuid4()),
                    message_type=MessageType.TASK_ASSIGNMENT,
                    sender="scheduler",
                    receiver=suitable_agent,
                    content={"task": task.dict()}
                )
                await self.message_bus.send_to_agent(suitable_agent, assignment_msg)
                
                logger.info(f"Task {task.task_id} assigned to agent {suitable_agent}")
            else:
                logger.warning(f"No suitable agent found for task {task.task_id}")
                
        except Exception as e:
            logger.error(f"Failed to assign task {task.task_id}: {e}")
    
    async def _find_suitable_agent(self, task: Task) -> Optional[str]:
        """查找合适的Agent"""
        db = SessionLocal()
        try:
            # 查询空闲的Agent
            agents = db.query(AgentDB).filter(
                AgentDB.status == AgentStatus.IDLE.value
            ).all()
            
            # 根据能力和性能评分排序
            suitable_agents = []
            for agent in agents:
                score = self._calculate_agent_score(agent, task)
                if score > 0:
                    suitable_agents.append((agent.agent_id, score))
            
            # 按分数排序,选择最高分的Agent
            if suitable_agents:
                suitable_agents.sort(key=lambda x: x[1], reverse=True)
                return suitable_agents[0][0]
            
            return None
        finally:
            db.close()
    
    def _calculate_agent_score(self, agent: AgentDB, task: Task) -> float:
        """计算Agent适合度分数"""
        score = agent.performance_score
        
        # 检查能力匹配
        if task.required_capabilities:
            agent_caps = set(agent.capabilities or [])
            required_caps = set(task.required_capabilities)
            if not required_caps.issubset(agent_caps):
                return 0  # 能力不匹配
            
            # 能力匹配度加分
            match_ratio = len(required_caps) / len(agent_caps) if agent_caps else 0
            score *= (1 + match_ratio)
        
        # 优先级加权
        priority_weights = {
            TaskPriority.LOW: 0.8,
            TaskPriority.NORMAL: 1.0,
            TaskPriority.HIGH: 1.2,
            TaskPriority.URGENT: 1.5
        }
        score *= priority_weights.get(task.priority, 1.0)
        
        return score
    
    async def handle_task_result(self, result_data: Dict):
        """处理任务结果"""
        try:
            task_id = result_data['task_id']
            agent_id = result_data['agent_id']
            success = result_data['success']
            
            # 更新数据库
            db = SessionLocal()
            try:
                task_db = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
                if task_db:
                    task_db.status = TaskStatus.COMPLETED.value if success else TaskStatus.FAILED.value
                    task_db.output_data = result_data.get('output_data')
                    task_db.completed_at = datetime.utcnow()
                    
                    if not success:
                        task_db.retry_count += 1
                        # 如果失败且还有重试次数,重新调度
                        if task_db.retry_count < task_db.max_retries:
                            task_db.status = TaskStatus.RETRY.value
                            # 重新创建任务
                            retry_task = Task(
                                task_id=f"{task_id}_retry_{task_db.retry_count}",
                                task_type=task_db.task_type,
                                priority=TaskPriority(task_db.priority),
                                input_data=task_db.input_data
                            )
                            await self.submit_task(retry_task)
                    
                    db.commit()
                    logger.info(f"Task {task_id} completed with status: {task_db.status}")
            finally:
                db.close()
            
            # 清理运行中的任务记录
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
            
            # 更新Agent状态为空闲
            await self._update_agent_status(agent_id, AgentStatus.IDLE)
            
        except Exception as e:
            logger.error(f"Failed to handle task result: {e}")
    
    async def _update_agent_status(self, agent_id: str, status: AgentStatus):
        """更新Agent状态"""
        db = SessionLocal()
        try:
            agent_db = db.query(AgentDB).filter(AgentDB.agent_id == agent_id).first()
            if agent_db:
                agent_db.status = status.value
                if status == AgentStatus.BUSY:
                    agent_db.current_task = self.running_tasks.get(agent_id)
                else:
                    agent_db.current_task = None
                agent_db.last_heartbeat = datetime.utcnow()
                db.commit()
        finally:
            db.close()
    
    async def register_agent(self, agent_info: Dict):
        """注册Agent"""
        try:
            db = SessionLocal()
            try:
                agent_db = AgentDB(
                    agent_id=agent_info['agent_id'],
                    name=agent_info['name'],
                    type=agent_info['type'],
                    capabilities=agent_info.get('capabilities', []),
                    metadata=agent_info.get('metadata', {})
                )
                db.add(agent_db)
                db.commit()
                
                self.agent_registry[agent_info['agent_id']] = agent_info
                logger.info(f"Agent {agent_info['agent_id']} registered")
            finally:
                db.close()
        except Exception as e:
            logger.error(f"Failed to register agent: {e}")
    
    async def handle_heartbeat(self, agent_id: str, heartbeat_data: Dict):
        """处理Agent心跳"""
        try:
            db = SessionLocal()
            try:
                agent_db = db.query(AgentDB).filter(AgentDB.agent_id == agent_id).first()
                if agent_db:
                    agent_db.last_heartbeat = datetime.utcnow()
                    agent_db.status = heartbeat_data.get('status', AgentStatus.IDLE.value)
                    agent_db.performance_score = heartbeat_data.get('performance_score', 100.0)
                    db.commit()
            finally:
                db.close()
        except Exception as e:
            logger.error(f"Failed to handle heartbeat for {agent_id}: {e}")
    
    def get_pending_tasks_count(self) -> int:
        """获取待处理任务数量"""
        return len(self.pending_tasks)
    
    def get_running_tasks_count(self) -> int:
        """获取运行中任务数量"""
        return len(self.running_tasks)
    
    async def check_timeouts(self):
        """检查超时任务"""
        db = SessionLocal()
        try:
            now = datetime.utcnow()
            timeout_tasks = db.query(TaskDB).filter(
                TaskDB.status == TaskStatus.RUNNING.value,
                TaskDB.timeout_at < now
            ).all()
            
            for task_db in timeout_tasks:
                logger.warning(f"Task {task_db.task_id} timed out")
                task_db.status = TaskStatus.FAILED.value
                task_db.output_data = {"error": "Task timeout"}
                db.commit()
                
                # 通知相关Agent
                if task_db.assigned_agent:
                    await self._update_agent_status(task_db.assigned_agent, AgentStatus.IDLE)
        finally:
            db.close()
