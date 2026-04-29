import asyncio
import time
from typing import Dict, Any
from datetime import datetime
from loguru import logger

from app.agents.base import BaseAgent
from app.models import TaskResult


class DataCollectionAgent(BaseAgent):
    """数据采集Agent"""
    
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "data_collector", message_bus, 
                        ["data_collection", "web_scraping", "api_integration"])
        
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        start_time = time.time()
        try:
            logger.info(f"DataCollector {self.agent_id} collecting data for task {task['task_id']}")
            await asyncio.sleep(2)
            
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
