# 多智能体协作系统 (Multi-Agent Collaboration System)

一个基于FastAPI的可扩展多智能体协作平台,支持任务调度、Agent管理和协同工作。

## 功能特性

- 🤖 **多种Agent类型**: 数据采集、数据处理、分析、协调、通知等
- 📊 **智能任务调度**: 基于能力和性能评分的任务分配
- 💬 **消息总线**: 基于Redis Pub/Sub的异步消息通信
- 🔄 **协同管理**: 支持多Agent协作完成任务
- 📈 **实时监控**: Agent状态、任务进度、系统统计
- 🔁 **自动重试**: 失败任务自动重试机制
- ⏱️ **超时控制**: 任务超时自动检测和处理

## 项目结构

```
AGENT_M_PROJECT/
├── main.py              # FastAPI主入口
├── config.py            # 系统配置
├── models.py            # 数据模型
├── agent.py             # Agent实现
├── message_bus.py       # 消息总线
├── task_scheduler.py    # 任务调度器
├── coordinator.py       # 协同管理器
├── utils.py             # 工具函数
├── requirements.txt     # 依赖包
└── .env.example         # 环境变量示例
```

## 安装

1. 克隆项目
```bash
cd AGENT_M_PROJECT
```

2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置环境变量
```bash
cp .env.example .env
# 编辑.env文件,根据需要修改配置
```

## 运行

### 方式1: 直接运行
```bash
python main.py
```

### 方式2: 使用uvicorn
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后访问:
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## API使用示例

### 1. 创建任务

```bash
curl -X POST "http://localhost:8000/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "data_collection",
    "priority": "normal",
    "input_data": {
      "source": "web",
      "url": "https://example.com"
    },
    "timeout": 300,
    "required_capabilities": ["data_collection"]
  }'
```

### 2. 查询任务状态

```bash
curl "http://localhost:8000/tasks/{task_id}"
```

### 3. 列出所有任务

```bash
curl "http://localhost:8000/tasks?status=pending&limit=50"
```

### 4. 查看Agent列表

```bash
curl "http://localhost:8000/agents"
```

### 5. 查看特定Agent

```bash
curl "http://localhost:8000/agents/{agent_id}"
```

### 6. 创建协作任务

```bash
curl -X POST "http://localhost:8000/collaborations" \
  -H "Content-Type: application/json" \
  -d '{
    "task_request": {
      "task_type": "complex_analysis",
      "priority": "high",
      "input_data": {"data": "sample"},
      "required_capabilities": ["data_analysis"]
    },
    "agents": ["collector_1", "processor_1", "analyst_1"]
  }'
```

### 7. 查看系统统计

```bash
curl "http://localhost:8000/stats"
```

## Python SDK使用示例

```python
import httpx
import asyncio

async def create_task():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/tasks",
            json={
                "task_type": "data_processing",
                "priority": "high",
                "input_data": {
                    "data": {"key": "value"},
                    "operation": "clean"
                },
                "timeout": 300
            }
        )
        return response.json()

# 运行
result = asyncio.run(create_task())
print(result)
```

## Agent类型

### 1. DataCollectionAgent (数据采集)
- 能力: data_collection, web_scraping, api_integration
- 用途: 从各种来源采集数据

### 2. DataProcessingAgent (数据处理)
- 能力: data_processing, data_cleaning, data_analysis, ml_inference
- 用途: 清洗、转换和处理数据

### 3. AnalysisAgent (数据分析)
- 能力: data_analysis, statistics, visualization, reporting
- 用途: 数据分析和洞察提取

### 4. CoordinatorAgent (协调器)
- 能力: task_decomposition, coordination, orchestration
- 用途: 任务分解和协调

### 5. NotificationAgent (通知)
- 能力: notification, reporting, alerting
- 用途: 发送通知和报告

## 配置说明

在`.env`文件中配置:

```env
# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# 数据库配置
DATABASE_URL=sqlite:///./agent_system.db

# Agent配置
MAX_AGENTS=50
TASK_TIMEOUT=300
HEARTBEAT_INTERVAL=30

# API配置
API_HOST=0.0.0.0
API_PORT=8000
```

## 架构设计

```
┌─────────────────────────────────────────┐
│          FastAPI Application            │
└──────────────┬──────────────────────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼───┐ ┌───▼────┐ ┌───▼────────┐
│ Task  │ │ Collab │ │  Agent     │
│Scheduler│ │Manager│ │ Registry   │
└───┬───┘ └───┬────┘ └───┬────────┘
    │          │          │
    └──────────┼──────────┘
               │
    ┌──────────▼──────────┐
    │   Message Bus       │
    │  (Redis Pub/Sub)    │
    └──────────┬──────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼───┐ ┌───▼────┐ ┌───▼────┐
│Agent 1│ │Agent 2 │ │Agent N │
└───────┘ └────────┘ └────────┘
```

## 扩展开发

### 创建自定义Agent

```python
from agent import BaseAgent
from models import TaskResult

class MyCustomAgent(BaseAgent):
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(
            agent_id, 
            name, 
            "custom_type", 
            message_bus,
            ["capability1", "capability2"]
        )
    
    async def execute_task(self, task: Dict[str, Any]) -> TaskResult:
        # 实现你的任务逻辑
        start_time = time.time()
        try:
            # 处理逻辑
            result_data = {"result": "success"}
            
            return TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=True,
                output_data=result_data,
                execution_time=time.time() - start_time
            )
        except Exception as e:
            return TaskResult(
                task_id=task['task_id'],
                agent_id=self.agent_id,
                success=False,
                error_message=str(e),
                execution_time=time.time() - start_time
            )
```

## 监控和日志

- 日志文件: `agent_system.log`
- 日志级别可在配置中调整
- 支持日志轮转和压缩

## 故障排除

### Redis连接失败
系统会自动降级到内存版消息总线,但建议安装Redis以获得完整功能:

```bash
# Docker方式运行Redis
docker run -d -p 6379:6379 redis:latest
```

### 数据库问题
默认使用SQLite,如需使用PostgreSQL或MySQL,修改`DATABASE_URL`:

```env
# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost/dbname

# MySQL
DATABASE_URL=mysql://user:password@localhost/dbname
```

## 技术栈

- **Web框架**: FastAPI
- **异步运行时**: Uvicorn
- **消息队列**: Redis Pub/Sub
- **数据库**: SQLAlchemy (支持SQLite/PostgreSQL/MySQL)
- **数据验证**: Pydantic
- **日志**: Loguru
- **任务队列**: Celery (可选)

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request!
