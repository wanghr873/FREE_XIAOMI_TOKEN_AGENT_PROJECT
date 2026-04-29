import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """系统配置类"""
    
    # Redis配置
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))
    
    # 数据库配置
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./agent_system.db")
    
    # Agent配置
    MAX_AGENTS: int = int(os.getenv("MAX_AGENTS", 50))
    TASK_TIMEOUT: int = int(os.getenv("TASK_TIMEOUT", 300))  # 秒
    HEARTBEAT_INTERVAL: int = int(os.getenv("HEARTBEAT_INTERVAL", 30))
    
    # 消息队列配置
    MESSAGE_QUEUE_SIZE: int = int(os.getenv("MESSAGE_QUEUE_SIZE", 10000))
    DEAD_LETTER_QUEUE: str = os.getenv("DEAD_LETTER_QUEUE", "dead_letter_queue")
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "agent_system.log")
    
    # API配置
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", 8000))
    
    # 应用配置
    APP_NAME: str = os.getenv("APP_NAME", "Multi-Agent Collaboration System")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局配置实例
settings = Settings()
