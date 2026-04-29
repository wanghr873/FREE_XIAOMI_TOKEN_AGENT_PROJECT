import asyncio
import json
import uuid
from typing import Dict, List, Callable, Optional, Any
from datetime import datetime
from loguru import logger
import redis.asyncio as redis

from app.models import Message, MessageType
from app.core.config import settings


class MessageBus:
    """消息总线 - 基于Redis Pub/Sub实现"""
    
    def __init__(self):
        self.redis_client = None
        self.pubsub = None
        self.subscribers: Dict[str, List[Callable]] = {}
        self.message_queue: asyncio.Queue = asyncio.Queue(maxsize=settings.MESSAGE_QUEUE_SIZE)
        self._running = False
        
    async def connect(self):
        """连接到Redis"""
        try:
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                decode_responses=True
            )
            # 测试连接
            await self.redis_client.ping()
            logger.info("Connected to Redis successfully")
            self._running = True
            
            # 启动消息处理循环
            asyncio.create_task(self._process_messages())
            
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    async def disconnect(self):
        """断开Redis连接"""
        self._running = False
        if self.redis_client:
            await self.redis_client.close()
            logger.info("Disconnected from Redis")
    
    async def publish(self, channel: str, message: Message):
        """发布消息到频道"""
        try:
            message_json = json.dumps(message.dict(), default=str)
            await self.redis_client.publish(channel, message_json)
            logger.debug(f"Published message to {channel}: {message.message_id}")
        except Exception as e:
            logger.error(f"Failed to publish message: {e}")
            # 将失败消息放入死信队列
            await self._send_to_dead_letter(message, str(e))
    
    async def send_to_agent(self, agent_id: str, message: Message):
        """发送消息给特定Agent"""
        channel = f"agent_{agent_id}"
        await self.publish(channel, message)
    
    async def subscribe(self, channel: str, callback: Callable):
        """订阅频道"""
        if channel not in self.subscribers:
            self.subscribers[channel] = []
            # 创建Redis pub/sub订阅
            asyncio.create_task(self._subscribe_channel(channel))
        
        self.subscribers[channel].append(callback)
        logger.info(f"Subscribed to channel: {channel}")
    
    async def _subscribe_channel(self, channel: str):
        """订阅Redis频道并监听消息"""
        try:
            pubsub = self.redis_client.pubsub()
            await pubsub.subscribe(channel)
            
            async for message in pubsub.listen():
                if message['type'] == 'message':
                    await self._handle_message(channel, message['data'])
        except Exception as e:
            logger.error(f"Error in subscription for {channel}: {e}")
    
    async def _handle_message(self, channel: str, data: str):
        """处理接收到的消息"""
        try:
            message_data = json.loads(data)
            message = Message(**message_data)
            
            # 调用所有订阅者的回调函数
            if channel in self.subscribers:
                for callback in self.subscribers[channel]:
                    try:
                        if asyncio.iscoroutinefunction(callback):
                            await callback(message)
                        else:
                            callback(message)
                    except Exception as e:
                        logger.error(f"Error in callback for channel {channel}: {e}")
        except Exception as e:
            logger.error(f"Failed to handle message: {e}")
    
    async def _process_messages(self):
        """消息处理循环"""
        while self._running:
            try:
                # 从队列中获取消息并处理
                if not self.message_queue.empty():
                    message = await self.message_queue.get()
                    # 这里可以添加额外的消息处理逻辑
                    self.message_queue.task_done()
                else:
                    await asyncio.sleep(0.1)
            except Exception as e:
                logger.error(f"Error in message processing loop: {e}")
                await asyncio.sleep(1)
    
    async def _send_to_dead_letter(self, message: Message, error: str):
        """发送失败消息到死信队列"""
        try:
            dead_letter_msg = {
                "original_message": message.dict(),
                "error": error,
                "timestamp": datetime.utcnow().isoformat()
            }
            await self.redis_client.lpush(
                settings.DEAD_LETTER_QUEUE,
                json.dumps(dead_letter_msg, default=str)
            )
            logger.warning(f"Message sent to dead letter queue: {message.message_id}")
        except Exception as e:
            logger.error(f"Failed to send to dead letter queue: {e}")
    
    async def get_queue_size(self) -> int:
        """获取消息队列大小"""
        return self.message_queue.qsize()
    
    async def get_active_subscriptions(self) -> List[str]:
        """获取活跃订阅列表"""
        return list(self.subscribers.keys())


class InMemoryMessageBus(MessageBus):
    """内存版消息总线 - 用于开发测试,不需要Redis"""
    
    def __init__(self):
        super().__init__()
        self.channels: Dict[str, List[Callable]] = {}
        self._running = False
        
    async def connect(self):
        """连接(内存版无需实际连接)"""
        self._running = True
        logger.info("In-memory message bus started")
        asyncio.create_task(self._process_messages())
    
    async def disconnect(self):
        """断开连接"""
        self._running = False
        logger.info("In-memory message bus stopped")
    
    async def publish(self, channel: str, message: Message):
        """发布消息"""
        if channel in self.channels:
            for callback in self.channels[channel]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(message)
                    else:
                        callback(message)
                except Exception as e:
                    logger.error(f"Error in callback: {e}")
        logger.debug(f"Published message to {channel}: {message.message_id}")
    
    async def subscribe(self, channel: str, callback: Callable):
        """订阅频道"""
        if channel not in self.channels:
            self.channels[channel] = []
        self.channels[channel].append(callback)
        logger.info(f"Subscribed to channel: {channel}")
    
    async def send_to_agent(self, agent_id: str, message: Message):
        """发送给特定Agent"""
        channel = f"agent_{agent_id}"
        await self.publish(channel, message)
