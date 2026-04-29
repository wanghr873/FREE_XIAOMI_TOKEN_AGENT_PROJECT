# 多智能体协作系统 - .env 配置说明

## Redis配置
REDIS_HOST=localhost          # Redis服务器地址
REDIS_PORT=6379               # Redis端口
REDIS_DB=0                    # Redis数据库编号

## 数据库配置
# SQLite (默认,无需额外安装)
DATABASE_URL=sqlite:///./agent_system.db

# PostgreSQL示例
# DATABASE_URL=postgresql://user:password@localhost:5432/agent_db

# MySQL示例
# DATABASE_URL=mysql://user:password@localhost:3306/agent_db

## Agent配置
MAX_AGENTS=50                 # 最大Agent数量
TASK_TIMEOUT=300              # 任务超时时间(秒)
HEARTBEAT_INTERVAL=30         # 心跳间隔(秒)

## 消息队列配置
MESSAGE_QUEUE_SIZE=10000      # 消息队列最大长度
DEAD_LETTER_QUEUE=dead_letter_queue  # 死信队列名称

## 日志配置
LOG_LEVEL=INFO                # 日志级别: DEBUG, INFO, WARNING, ERROR
LOG_FILE=agent_system.log     # 日志文件名

## API配置
API_HOST=0.0.0.0              # API监听地址
API_PORT=8000                 # API端口
