import time
from typing import Dict, Any, List
from loguru import logger

from app.agents.base import BaseAgent
from app.models import TaskResult


class CoordinatorAgent(BaseAgent):
    """协调Agent - 负责任务分解和协调"""
    
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "coordinator", message_bus,
                        ["task_decomposition", "coordination", "orchestration"])
        
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        start_time = time.time()
        try:
            logger.info(f"Coordinator {self.agent_id} coordinating task {task['task_id']}")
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
        return [
            {"task_type": "data_collection", "priority": "high"},
            {"task_type": "data_processing", "priority": "normal"},
            {"task_type": "analysis", "priority": "normal"}
        ]
