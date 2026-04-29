"""
工具函数模块
"""
import uuid
from datetime import datetime
from typing import Dict, Any


def generate_id(prefix: str = "") -> str:
    """生成唯一ID"""
    unique_id = str(uuid.uuid4())
    if prefix:
        return f"{prefix}_{unique_id}"
    return unique_id


def generate_task_id() -> str:
    """生成任务ID"""
    return generate_id("task")


def generate_agent_id() -> str:
    """生成Agent ID"""
    return generate_id("agent")


def format_datetime(dt: datetime = None) -> str:
    """格式化日期时间"""
    if dt is None:
        dt = datetime.utcnow()
    return dt.isoformat()


def parse_datetime(dt_str: str) -> datetime:
    """解析日期时间字符串"""
    return datetime.fromisoformat(dt_str)


def validate_task_data(task_data: Dict[str, Any]) -> bool:
    """验证任务数据"""
    required_fields = ["task_id", "task_type", "input_data"]
    return all(field in task_data for field in required_fields)


def calculate_priority_score(priority: str) -> float:
    """计算优先级分数"""
    priority_map = {
        "low": 1,
        "normal": 2,
        "high": 3,
        "urgent": 4
    }
    return priority_map.get(priority.lower(), 2)
