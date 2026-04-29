# 系统架构说明

## 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Application                   │
│                   (main.py - 主入口)                      │
└──────────────┬──────────────────────────────────────────┘
               │
    ┌──────────┴──────────┬──────────────────┐
    │                     │                  │
┌───▼────────┐   ┌───────▼────────┐  ┌─────▼──────────┐
│ Task       │   │Collaboration   │  │ Agent          │
│ Scheduler  │   │ Manager        │  │ Registry       │
│(task_sched-│   │(coordinator.py)│  │ (agents)       │
│ uler.py)   │   │                │  │                │
└─────┬──────┘   └───────┬────────┘  └─────┬──────────┘
      │                  │                  │
      └──────────────────┼──────────────────┘
                         │
              ┌──────────▼──────────┐
              │   Message Bus       │
              │ (message_bus.py)    │
              │  Redis Pub/Sub      │
              └──────────┬──────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
   ┌─────▼─────┐  ┌─────▼─────┐  ┌─────▼─────┐
   │ Agent 1   │  │ Agent 2   │  │ Agent N   │
   │(agent.py) │  │(agent.py) │  │(agent.py) │
   └───────────┘  └───────────┘  └───────────┘
```

## 核心组件

### 1. FastAPI应用层 (main.py)
**职责**: 
- HTTP API端点
- 请求路由和验证
- 生命周期管理
- 系统集成

**主要功能**:
- RESTful API接口
- 自动API文档生成
- 异步请求处理
- 健康检查和监控

### 2. 配置管理 (config.py)
**职责**:
- 环境变量加载
- 系统配置管理
- 默认值设置

**配置项**:
- Redis连接配置
- 数据库URL
- Agent参数
- 日志级别

### 3. 数据模型层 (models.py)
**职责**:
- 数据库表定义
- Pydantic验证模型
- 数据序列化

**核心模型**:
- `AgentDB`: Agent信息存储
- `TaskDB`: 任务信息存储
- `CollaborationLog`: 协作日志
- `Message`: 消息格式定义

### 4. Agent系统 (agent.py)
**职责**:
- Agent基类定义
- 具体Agent实现
- 任务执行逻辑

**Agent类型**:
```
BaseAgent (抽象基类)
├── DataCollectionAgent    # 数据采集
├── DataProcessingAgent    # 数据处理
├── AnalysisAgent          # 数据分析
├── CoordinatorAgent       # 任务协调
└── NotificationAgent      # 通知发送
```

**Agent生命周期**:
1. 注册 (register)
2. 启动 (start)
3. 心跳循环 (heartbeat_loop)
4. 消息监听 (message_listener)
5. 任务执行 (execute_task)
6. 结果返回 (send_result)

### 5. 消息总线 (message_bus.py)
**职责**:
- 异步消息传递
- Pub/Sub模式实现
- 消息路由

**两种实现**:
- `MessageBus`: 基于Redis的生产版本
- `InMemoryMessageBus`: 内存版开发测试用

**消息类型**:
- TASK_ASSIGNMENT: 任务分配
- TASK_RESULT: 任务结果
- AGENT_HEARTBEAT: 心跳
- AGENT_REGISTER: 注册
- COORDINATION: 协调
- RESOURCE_REQUEST/RESPONSE: 资源请求/响应

### 6. 任务调度器 (task_scheduler.py)
**职责**:
- 任务提交和分配
- Agent选择算法
- 任务状态跟踪
- 超时检测

**调度流程**:
```
任务提交 → 验证 → 查找合适Agent → 分配 → 执行 → 结果处理
                                    ↓
                              能力匹配检查
                              性能评分计算
                              优先级加权
```

**Agent评分算法**:
```python
score = performance_score × capability_match × priority_weight
```

### 7. 协同管理器 (coordinator.py)
**职责**:
- 多Agent协作管理
- 协作会话维护
- 消息协调

**协作流程**:
1. 创建协作会话
2. 通知参与Agent
3. 协调消息传递
4. 监控完成状态
5. 记录协作日志

### 8. 工具模块 (utils.py)
**职责**:
- ID生成
- 日期时间处理
- 日志配置
- 数据验证

## 数据流

### 任务执行流程

```
Client Request
     │
     ▼
FastAPI Endpoint
     │
     ▼
TaskScheduler.submit_task()
     │
     ├─→ Save to Database
     │
     ├─→ Find Suitable Agent
     │       │
     │       ├─→ Query Idle Agents
     │       ├─→ Calculate Scores
     │       └─→ Select Best Agent
     │
     ├─→ Update Task Status
     │
     └─→ Send via MessageBus
             │
             ▼
        Agent.message_listener()
             │
             ▼
        Agent.execute_task()
             │
             ├─→ Process Task
             ├─→ Generate Result
             └─→ Send Result
                     │
                     ▼
                MessageBus.publish()
                     │
                     ▼
                TaskScheduler.handle_task_result()
                     │
                     ├─→ Update Database
                     ├─→ Update Agent Status
                     └─→ Check Retry
```

### Agent注册流程

```
Agent.start()
     │
     ▼
Agent.register()
     │
     ▼
MessageBus.publish("agent_registry")
     │
     ▼
TaskScheduler.handle_agent_registration()
     │
     ├─→ Save Agent to Database
     └─→ Add to Registry
```

### 心跳机制

```
Agent.heartbeat_loop()
     │
     ├─→ Wait (HEARTBEAT_INTERVAL)
     │
     ├─→ Create Heartbeat Message
     │
     ├─→ Publish to "agent_heartbeat"
     │
     └─→ TaskScheduler.handle_heartbeat()
              │
              ├─→ Update last_heartbeat
              ├─→ Update status
              └─→ Update performance_score
```

## 数据库设计

### agents表
```sql
id (PK)
agent_id (UNIQUE, INDEX)
name
type
status
current_task
capabilities (JSON)
performance_score
last_heartbeat
created_at
metadata (JSON)
```

### tasks表
```sql
id (PK)
task_id (UNIQUE, INDEX)
task_type
priority
status
assigned_agent
input_data (JSON)
output_data (JSON)
retry_count
max_retries
created_at
started_at
completed_at
timeout_at
```

### collaboration_logs表
```sql
id (PK)
collaboration_id (INDEX)
agents_involved (JSON)
task_id
messages (JSON)
created_at
```

## 扩展性设计

### 水平扩展
- 无状态Agent设计
- Redis支持分布式部署
- 负载均衡-ready

### 垂直扩展
- 模块化架构
- 插件式Agent添加
- 配置驱动

### 添加新Agent步骤
1. 继承`BaseAgent`类
2. 实现`execute_task()`方法
3. 在`main.py`中注册
4. 配置能力和元数据

### 自定义任务类型
1. 定义任务输入格式
2. 创建对应的Agent
3. 注册到调度器
4. 更新能力列表

## 容错机制

### 1. 任务重试
- 自动检测失败
- 可配置重试次数
- 指数退避(可扩展)

### 2. 超时控制
- 定期超时检查
- 自动标记失败
- 释放Agent资源

### 3. 死信队列
- 失败消息捕获
- 错误信息记录
- 后续人工处理

### 4. Agent离线检测
- 心跳超时判断
- 自动标记离线
- 任务重新分配

## 性能优化

### 异步处理
- asyncio并发
- 非阻塞I/O
- 并行任务执行

### 连接池
- 数据库连接复用
- Redis连接池
- 资源高效利用

### 缓存策略
- Agent注册表缓存
- 频繁查询优化
- 内存数据结构

## 安全考虑

### 1. 输入验证
- Pydantic模型验证
- 数据类型检查
- 边界值处理

### 2. 访问控制
- API认证(可扩展)
- 权限管理(可扩展)
- 速率限制(可扩展)

### 3. 数据安全
- SQL注入防护(SQLAlchemy ORM)
- XSS防护
- 敏感信息加密(可扩展)

## 监控和日志

### 日志系统
- Loguru结构化日志
- 控制台+文件输出
- 日志轮转和压缩

### 监控指标
- 任务统计
- Agent状态
- 队列长度
- 系统健康度

### 可观测性
- API端点监控
- 数据库查询日志
- 消息追踪(correlation_id)

## 技术选型理由

| 组件 | 选择 | 理由 |
|------|------|------|
| Web框架 | FastAPI | 异步支持、自动文档、高性能 |
| 消息队列 | Redis Pub/Sub | 轻量、快速、易部署 |
| ORM | SQLAlchemy | 成熟、灵活、多数据库支持 |
| 数据验证 | Pydantic | 与FastAPI集成好、类型安全 |
| 日志 | Loguru | 简洁、功能强大、易用 |
| 异步 | asyncio | Python原生、生态完善 |

## 未来改进方向

1. **认证授权**: JWT/OAuth2集成
2. **WebSocket**: 实时推送
3. **Celery集成**: 复杂任务队列
4. **监控系统**: Prometheus + Grafana
5. **容器化**: Docker + Kubernetes
6. **AI增强**: LLM集成
7. **可视化**: Web Dashboard
8. **测试覆盖**: 单元测试 + 集成测试
