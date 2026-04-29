"""
FastAPI应用主入口
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from loguru import logger

from app.core.config import settings
from app.core.logger import setup_logger
from app.core.database import init_db
from app.api.routes import tasks_router, agents_router, collaborations_router, system_router
from app.services.message_bus import MessageBus, InMemoryMessageBus
from app.services.task_scheduler import TaskScheduler
from app.services.collaboration_manager import CollaborationManager
from app.agents import (
    DataCollectionAgent, DataProcessingAgent, AnalysisAgent,
    CoordinatorAgent, NotificationAgent
)


# 全局变量
message_bus = None
task_scheduler = None
collaboration_manager = None
agents = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    setup_logger()
    logger.info("Starting Multi-Agent System...")
    
    # 初始化数据库
    init_db()
    logger.info("Database initialized")
    
    # 初始化消息总线
    global message_bus, task_scheduler, collaboration_manager
    try:
        message_bus = MessageBus()
        await message_bus.connect()
        logger.info("Redis message bus connected")
    except Exception as e:
        logger.warning(f"Redis connection failed, using in-memory message bus: {e}")
        message_bus = InMemoryMessageBus()
        await message_bus.connect()
    
    # 初始化任务调度器
    task_scheduler = TaskScheduler(message_bus)
    
    # 初始化协同管理器
    collaboration_manager = CollaborationManager(message_bus, task_scheduler)
    
    # 注册消息处理回调
    await message_bus.subscribe("task_results", handle_task_result)
    await message_bus.subscribe("agent_registry", handle_agent_registration)
    await message_bus.subscribe("agent_heartbeat", handle_agent_heartbeat)
    await message_bus.subscribe("coordination", handle_coordination_message)
    
    # 启动示例Agent
    await start_example_agents()
    
    # 启动超时检查任务
    asyncio.create_task(timeout_checker())
    
    logger.info("Multi-Agent System started successfully")
    
    yield
    
    # 关闭时清理
    logger.info("Shutting down Multi-Agent System...")
    if message_bus:
        await message_bus.disconnect()
    logger.info("System shutdown complete")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    description="A scalable multi-agent collaboration platform",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# 注册路由
app.include_router(tasks_router, prefix="/api/v1")
app.include_router(agents_router, prefix="/api/v1")
app.include_router(collaborations_router, prefix="/api/v1")
app.include_router(system_router, prefix="/api/v1")


async def start_example_agents():
    """启动示例Agent"""
    global agents
    
    # 数据采集Agent
    collector = DataCollectionAgent(
        agent_id="collector_1",
        name="Data Collector 1",
        message_bus=message_bus
    )
    await collector.start()
    agents["collector_1"] = collector
    
    # 数据处理Agent
    processor = DataProcessingAgent(
        agent_id="processor_1",
        name="Data Processor 1",
        message_bus=message_bus
    )
    await processor.start()
    agents["processor_1"] = processor
    
    # 分析Agent
    analyst = AnalysisAgent(
        agent_id="analyst_1",
        name="Data Analyst 1",
        message_bus=message_bus
    )
    await analyst.start()
    agents["analyst_1"] = analyst
    
    # 协调Agent
    coordinator = CoordinatorAgent(
        agent_id="coordinator_1",
        name="Task Coordinator 1",
        message_bus=message_bus
    )
    await coordinator.start()
    agents["coordinator_1"] = coordinator
    
    # 通知Agent
    notifier = NotificationAgent(
        agent_id="notifier_1",
        name="Notification Agent 1",
        message_bus=message_bus
    )
    await notifier.start()
    agents["notifier_1"] = notifier
    
    logger.info(f"Started {len(agents)} example agents")


async def handle_task_result(message):
    """处理任务结果"""
    await task_scheduler.handle_task_result(message.content)


async def handle_agent_registration(message):
    """处理Agent注册"""
    await task_scheduler.register_agent(message.content)


async def handle_agent_heartbeat(message):
    """处理Agent心跳"""
    await task_scheduler.handle_heartbeat(message.sender, message.content)


async def handle_coordination_message(message):
    """处理协调消息"""
    await collaboration_manager.handle_coordination_message(message)


async def timeout_checker():
    """定期检查超时任务"""
    while True:
        await asyncio.sleep(60)
        try:
            await task_scheduler.check_timeouts()
        except Exception as e:
            logger.error(f"Error in timeout checker: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
