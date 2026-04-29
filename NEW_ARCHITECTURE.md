# 模块化分层架构说明

## 📁 新目录结构

```
AGENT_M_PROJECT/
├── app/                          # 核心应用包
│   ├── __init__.py              # 包初始化
│   ├── main.py                  # FastAPI应用入口
│   │
│   ├── core/                    # 核心配置和工具
│   │   ├── __init__.py
│   │   ├── config.py            # 系统配置
│   │   ├── database.py          # 数据库连接
│   │   └── logger.py            # 日志配置
│   │
│   ├── models/                  # 数据模型层
│   │   ├── __init__.py
│   │   ├── enums.py             # 枚举定义
│   │   ├── database_models.py   # SQLAlchemy模型
│   │   └── schemas.py           # Pydantic schemas
│   │
│   ├── agents/                  # Agent实现层
│   │   ├── __init__.py
│   │   ├── base.py              # Agent基类
│   │   ├── data_collection.py   # 数据采集Agent
│   │   ├── data_processing.py   # 数据处理Agent
│   │   ├── analysis.py          # 数据分析Agent
│   │   ├── coordinator.py       # 协调Agent
│   │   └── notification.py      # 通知Agent
│   │
│   ├── services/                # 业务服务层
│   │   ├── __init__.py
│   │   ├── message_bus.py       # 消息总线
│   │   ├── task_scheduler.py    # 任务调度器
│   │   └── collaboration_manager.py  # 协作管理器
│   │
│   ├── api/                     # API路由层
│   │   ├── __init__.py
│   │   └── routes/              # 路由模块
│   │       ├── __init__.py
│   │       ├── tasks.py         # 任务相关API
│   │       ├── agents.py        # Agent相关API
│   │       ├── collaborations.py # 协作相关API
│   │       └── system.py        # 系统相关API
│   │
│   └── utils.py                 # 工具函数
│
├── tests/                       # 测试目录
│   └── __init__.py
│
├── main.py                      # 项目根入口
├── requirements.txt             # Python依赖
├── .env.example                 # 环境变量模板
├── .gitignore                   # Git忽略规则
├── start.bat                    # Windows启动脚本
├── test_client.py               # API测试客户端
├── README.md                    # 项目说明
├── QUICKSTART.md                # 快速开始
├── ARCHITECTURE.md              # 架构说明(旧版)
└── NEW_ARCHITECTURE.md          # 新架构说明(本文档)
```

## 🏗️ 架构分层

### 1. **Core Layer (核心层)** - `app/core/`
**职责**: 提供基础配置和基础设施
- 配置管理 (config.py)
- 数据库连接 (database.py)
- 日志系统 (logger.py)

**特点**: 
- 无业务逻辑
- 被所有其他层依赖
- 不包含具体实现细节

### 2. **Models Layer (模型层)** - `app/models/`
**职责**: 定义数据结构和验证规则
- 枚举类型 (enums.py)
- 数据库模型 (database_models.py)
- API schemas (schemas.py)

**特点**:
- 纯数据定义
- 无业务逻辑
- 提供类型安全

### 3. **Agents Layer (Agent层)** - `app/agents/`
**职责**: 实现具体的智能体逻辑
- Agent基类 (base.py)
- 各种具体Agent实现

**特点**:
- 继承BaseAgent
- 实现execute_task方法
- 通过消息总线通信

### 4. **Services Layer (服务层)** - `app/services/`
**职责**: 核心业务逻辑和服务
- 消息传递 (message_bus.py)
- 任务调度 (task_scheduler.py)
- 协作管理 (collaboration_manager.py)

**特点**:
- 包含核心业务逻辑
- 协调各组件工作
- 可独立测试

### 5. **API Layer (API层)** - `app/api/`
**职责**: HTTP接口和路由
- RESTful API端点
- 请求验证
- 响应格式化

**特点**:
- 薄封装层
- 委托给services处理
- 易于替换为其他接口(如gRPC)

### 6. **Utils (工具层)** - `app/utils.py`
**职责**: 通用工具函数
- ID生成
- 日期处理
- 数据验证

## 🔄 依赖关系

```
API Layer
    ↓
Services Layer
    ↓
Agents Layer
    ↓
Models Layer
    ↓
Core Layer
```

**原则**: 
- 上层可以依赖下层
- 下层不能依赖上层
- 同层之间尽量减少依赖

## 🚀 启动方式

### 方式1: 直接运行
```bash
python main.py
```

### 方式2: 使用uvicorn
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 方式3: Windows启动脚本
```bash
start.bat
```

## 📊 API端点变化

新架构下,所有API都增加了版本前缀 `/api/v1`:

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | `/api/v1/tasks` | 创建任务 |
| GET | `/api/v1/tasks/{id}` | 查询任务 |
| GET | `/api/v1/tasks` | 列出任务 |
| GET | `/api/v1/agents` | 列出Agent |
| GET | `/api/v1/agents/{id}` | 查询Agent |
| POST | `/api/v1/collaborations` | 创建协作 |
| GET | `/api/v1/collaborations` | 列出协作 |
| GET | `/api/v1/health` | 健康检查 |
| GET | `/api/v1/stats` | 系统统计 |

## ✨ 新架构优势

### 1. **清晰的模块划分**
- 每个模块职责单一
- 易于理解和维护
- 降低耦合度

### 2. **更好的可扩展性**
- 添加新Agent: 在`app/agents/`下新建文件
- 添加新API: 在`app/api/routes/`下新建路由
- 添加新服务: 在`app/services/`下新建服务

### 3. **便于测试**
- 各层可独立测试
- Services层可单元测试
- API层可集成测试

### 4. **支持团队协作**
- 不同开发者负责不同模块
- 减少代码冲突
- 并行开发

### 5. **符合最佳实践**
- 分层架构
- 关注点分离
- 依赖倒置

## 🔧 开发指南

### 添加新的Agent

1. 在`app/agents/`下创建新文件,如`custom_agent.py`
2. 继承`BaseAgent`类
3. 实现`execute_task`方法
4. 在`app/agents/__init__.py`中导出
5. 在`app/main.py`的`start_example_agents()`中注册

```python
# app/agents/custom_agent.py
from app.agents.base import BaseAgent
from app.models import TaskResult

class CustomAgent(BaseAgent):
    def __init__(self, agent_id: str, name: str, message_bus):
        super().__init__(agent_id, name, "custom_type", message_bus,
                        ["capability1", "capability2"])
    
    async def execute_task(self, task: dict) -> TaskResult:
        # 实现任务逻辑
        pass
```

### 添加新的API端点

1. 在`app/api/routes/`下创建新文件,如`custom.py`
2. 定义路由和端点
3. 在`app/api/routes/__init__.py`中导出
4. 在`app/main.py`中注册路由

```python
# app/api/routes/custom.py
from fastapi import APIRouter

router = APIRouter(prefix="/custom", tags=["Custom"])

@router.get("")
async def get_custom():
    return {"message": "Custom endpoint"}
```

### 添加新的Service

1. 在`app/services/`下创建新文件
2. 实现业务逻辑
3. 在`app/services/__init__.py`中导出
4. 在其他模块中导入使用

## 📝 迁移说明

从旧架构迁移到新架构:

### 文件映射
| 旧文件 | 新位置 |
|--------|--------|
| config.py | app/core/config.py |
| models.py | app/models/ (拆分) |
| agent.py | app/agents/ (拆分) |
| message_bus.py | app/services/message_bus.py |
| task_scheduler.py | app/services/task_scheduler.py |
| coordinator.py | app/services/collaboration_manager.py |
| utils.py | app/utils.py |
| main.py | app/main.py + main.py |

### 导入路径变化
```python
# 旧
from models import Task
from config import settings

# 新
from app.models import Task
from app.core.config import settings
```

## 🎯 下一步优化建议

1. **添加单元测试**: 在`tests/`目录下为各层编写测试
2. **添加Docker支持**: 创建Dockerfile和docker-compose.yml
3. **添加CI/CD**: 配置GitHub Actions或GitLab CI
4. **添加监控**: 集成Prometheus + Grafana
5. **添加文档**: 使用Sphinx生成API文档
6. **性能优化**: 添加缓存层(Redis)
7. **安全增强**: 添加JWT认证和权限控制

## 📚 参考资源

- [FastAPI官方文档](https://fastapi.tiangolo.com/)
- [SQLAlchemy文档](https://docs.sqlalchemy.org/)
- [Pydantic文档](https://docs.pydantic.dev/)
- [Python项目结构最佳实践](https://docs.python-guide.org/writing/structure/)
