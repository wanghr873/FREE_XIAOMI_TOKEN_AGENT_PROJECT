import asyncio
import time
from typing import Dict, Any
from loguru import logger

from app.agents.base import BaseAgent
from app.models import TaskResult


class DataProcessingAgent(BaseAgent):
    """数据处理Agent"""
    
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "data_processor", message_bus,
                        ["data_processing", "data_cleaning", "data_analysis", "ml_inference"])
        
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        start_time = time.time()
        try:
            logger.info(f"DataProcessor {self.agent_id} processing task {task['task_id']}")
            await asyncio.sleep(3)
            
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
