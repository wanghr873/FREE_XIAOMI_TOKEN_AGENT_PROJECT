# Agent系统架构图

## 🤖 Agent层级关系图

```mermaid
graph TB
    subgraph "Agent基类层"
        BaseAgent[BaseAgent<br/>抽象基类]
    end
    
    subgraph "具体Agent实现层"
        DataCollection[DataCollectionAgent<br/>数据采集Agent]
        DataProcessing[DataProcessingAgent<br/>数据处理Agent]
        Analysis[AnalysisAgent<br/>数据分析Agent]
        Coordinator[CoordinatorAgent<br/>协调Agent]
        Notification[NotificationAgent<br/>通知Agent]
    end
    
    subgraph "Agent能力"
        Cap1[data_collection<br/>web_scraping<br/>api_integration]
        Cap2[data_processing<br/>data_cleaning<br/>data_analysis<br/>ml_inference]
        Cap3[data_analysis<br/>statistics<br/>visualization<br/>reporting]
        Cap4[task_decomposition<br/>coordination<br/>orchestration]
        Cap5[notification<br/>reporting<br/>alerting]
    end
    
    BaseAgent --> DataCollection
    BaseAgent --> DataProcessing
    BaseAgent --> Analysis
    BaseAgent --> Coordinator
    BaseAgent --> Notification
    
    DataCollection --> Cap1
    DataProcessing --> Cap2
    Analysis --> Cap3
    Coordinator --> Cap4
    Notification --> Cap5
    
    style BaseAgent fill:#e1f5ff,stroke:#01579b,stroke-width:3px
    style DataCollection fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style DataProcessing fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style Analysis fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    style Coordinator fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    style Notification fill:#fff8e1,stroke:#ff6f00,stroke-width:2px
```

## 🔄 Agent协作流程图

```mermaid
graph LR
    subgraph "任务流程"
        Task[任务提交] --> Scheduler[TaskScheduler<br/>任务调度器]
        Scheduler --> FindAgent[查找合适Agent]
        FindAgent --> Assign[分配任务]
        Assign --> Execute[Agent执行]
        Execute --> Result[返回结果]
        Result --> Update[更新状态]
    end
    
    subgraph "Agent池"
        Agent1[DataCollectionAgent]
        Agent2[DataProcessingAgent]
        Agent3[AnalysisAgent]
        Agent4[CoordinatorAgent]
        Agent5[NotificationAgent]
    end
    
    FindAgent -.-> Agent1
    FindAgent -.-> Agent2
    FindAgent -.-> Agent3
    FindAgent -.-> Agent4
    FindAgent -.-> Agent5
    
    style Task fill:#bbdefb,stroke:#0d47a1,stroke-width:2px
    style Scheduler fill:#ffe0b2,stroke:#e65100,stroke-width:2px
    style Execute fill:#c8e6c9,stroke:#1b5e20,stroke-width:2px
```

## 📡 消息通信架构

```mermaid
graph TB
    subgraph "Message Bus 消息总线"
        MB[MessageBus<br/>Redis Pub/Sub]
    end
    
    subgraph "Publishers 发布者"
        Scheduler[TaskScheduler]
        Agents[Agents]
    end
    
    subgraph "Channels 频道"
        CH1[agent_registry]
        CH2[agent_heartbeat]
        CH3[task_results]
        CH4[coordination]
        CH5[agent_{id}]
    end
    
    subgraph "Subscribers 订阅者"
        Sub1[TaskScheduler]
        Sub2[CollaborationManager]
        Sub3[Individual Agents]
    end
    
    Scheduler -->|publish| CH1
    Scheduler -->|publish| CH2
    Agents -->|publish| CH3
    Agents -->|publish| CH4
    MB -->|send_to| CH5
    
    CH1 -->|subscribe| Sub1
    CH2 -->|subscribe| Sub1
    CH3 -->|subscribe| Sub1
    CH4 -->|subscribe| Sub2
    CH5 -->|subscribe| Sub3
    
    style MB fill:#ffccbc,stroke:#bf360c,stroke-width:3px
    style Scheduler fill:#b3e5fc,stroke:#01579b,stroke-width:2px
    style Agents fill:#c8e6c9,stroke:#1b5e20,stroke-width:2px
```

## 🏗️ 完整系统架构

```mermaid
graph TB
    subgraph "Client Layer 客户端层"
        Client[HTTP Client / API Consumer]
    end
    
    subgraph "API Layer API层"
        API[FastAPI Application]
        Routes[API Routes<br/>tasks/agents/collaborations/system]
    end
    
    subgraph "Service Layer 服务层"
        TS[TaskScheduler<br/>任务调度器]
        MB[MessageBus<br/>消息总线]
        CM[CollaborationManager<br/>协作管理器]
    end
    
    subgraph "Agent Layer Agent层"
        DC[DataCollectionAgent]
        DP[DataProcessingAgent]
        AN[AnalysisAgent]
        CO[CoordinatorAgent]
        NO[NotificationAgent]
    end
    
    subgraph "Infrastructure Layer 基础设施层"
        DB[(Database<br/>SQLite/PostgreSQL)]
        Redis[(Redis<br/>Pub/Sub)]
        Logger[Logger<br/>Loguru]
    end
    
    Client --> API
    API --> Routes
    Routes --> TS
    Routes --> CM
    TS --> MB
    CM --> MB
    MB --> DC
    MB --> DP
    MB --> AN
    MB --> CO
    MB --> NO
    
    DC -.-> DB
    DP -.-> DB
    AN -.-> DB
    CO -.-> DB
    NO -.-> DB
    
    MB -.-> Redis
    API -.-> Logger
    
    style Client fill:#e3f2fd,stroke:#0d47a1,stroke-width:2px
    style API fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style TS fill:#ffe0b2,stroke:#e65100,stroke-width:2px
    style MB fill:#ffccbc,stroke:#bf360c,stroke-width:2px
    style DC fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style DP fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style AN fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    style CO fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    style NO fill:#fff8e1,stroke:#ff6f00,stroke-width:2px
    style DB fill:#e0e0e0,stroke:#424242,stroke-width:2px
    style Redis fill:#ffab91,stroke:#bf360c,stroke-width:2px
```

## 📊 Agent能力矩阵

| Agent类型 | 核心能力 | 应用场景 | 优先级支持 |
|----------|---------|---------|-----------|
| **DataCollectionAgent** | 数据采集、网页抓取、API集成 | 数据收集、信息获取 | 所有优先级 |
| **DataProcessingAgent** | 数据处理、清洗、分析、ML推理 | 数据预处理、特征工程 | 所有优先级 |
| **AnalysisAgent** | 数据分析、统计、可视化、报告 | 业务分析、洞察提取 | HIGH/URGENT |
| **CoordinatorAgent** | 任务分解、协调、编排 | 复杂任务管理 | URGENT |
| **NotificationAgent** | 通知、报告、告警 | 结果推送、状态通知 | NORMAL/HIGH |

## 🎯 Agent选择算法

```mermaid
graph TD
    Start[任务提交] --> CheckCaps{能力匹配?}
    CheckCaps -->|否| Reject[排除该Agent]
    CheckCaps -->|是| CalcScore[计算评分]
    
    CalcScore --> BaseScore[基础性能分]
    BaseScore --> CapMatch[能力匹配度加权]
    CapMatch --> PriorityWeight[优先级加权]
    PriorityWeight --> FinalScore[最终评分]
    
    FinalScore --> Compare{比较所有Agent}
    Compare --> Select[选择最高分Agent]
    Select --> Assign[分配任务]
    
    Reject --> NextAgent[检查下一个Agent]
    NextAgent --> CheckCaps
    
    style Start fill:#bbdefb,stroke:#0d47a1,stroke-width:2px
    style Select fill:#c8e6c9,stroke:#1b5e20,stroke-width:2px
    style Assign fill:#ffe0b2,stroke:#e65100,stroke-width:2px
```

## 🔄 Agent生命周期

```mermaid
stateDiagram-v2
    [*] --> Created: 创建Agent实例
    Created --> Registering: 调用start()
    Registering --> Registered: 向系统注册
    Registered --> Idle: 注册成功
    
    Idle --> Busy: 接收任务
    Busy --> Processing: 执行任务
    Processing --> Idle: 任务完成
    Processing --> Error: 任务失败
    
    Error --> Idle: 错误处理
    Error --> Offline: 严重错误
    
    Idle --> Heartbeat: 心跳循环
    Heartbeat --> Idle: 发送心跳
    
    Idle --> Offline: 手动下线
    Offline --> [*]: Agent停止
    
    note right of Idle
        等待任务分配
        定期发送心跳
    end note
    
    note right of Busy
        正在执行任务
        状态更新为BUSY
    end note
    
    note right of Heartbeat
        每30秒发送一次
        包含状态和性能信息
    end note
```

## 📈 性能指标

### Agent性能评分公式

```
最终评分 = 基础性能分 × 能力匹配度 × 优先级权重

其中:
- 基础性能分: 0-100 (根据历史表现)
- 能力匹配度: 1.0 - 2.0 (所需能力/总能力)
- 优先级权重:
  * LOW: 0.8
  * NORMAL: 1.0
  * HIGH: 1.2
  * URGENT: 1.5
```

### 示例计算

假设有一个HIGH优先级的数据分析任务:

| Agent | 基础分 | 能力匹配 | 优先级权重 | 最终评分 |
|-------|--------|---------|-----------|---------|
| AnalysisAgent | 95 | 1.8 | 1.2 | **205.2** ✅ |
| DataProcessingAgent | 88 | 1.2 | 1.2 | 126.72 |
| DataCollectionAgent | 90 | 0.0 | 1.2 | 0 (不匹配) |

**结果**: AnalysisAgent被选中执行任务

---

## 🚀 快速查看Agent状态

启动系统后,可以通过以下API查看Agent状态:

```bash
# 查看所有Agent
curl http://localhost:8000/api/v1/agents

# 查看特定Agent
curl http://localhost:8000/api/v1/agents/collector_1

# 查看系统统计
curl http://localhost:8000/api/v1/stats
```
