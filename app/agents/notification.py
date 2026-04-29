import asyncio
import time
from typing import Dict, Any
from loguru import logger

from app.agents.base import BaseAgent
from app.models import TaskResult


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
