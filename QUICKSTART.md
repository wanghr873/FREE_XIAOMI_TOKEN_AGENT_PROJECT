# 快速开始指南

## 方式一: 使用启动脚本 (推荐)

Windows用户直接双击运行:
```
start.bat
```

或在命令行中运行:
```bash
start.bat
```

脚本会自动:
1. 检查Python环境
2. 创建虚拟环境
3. 安装依赖
4. 创建配置文件
5. 启动服务

## 方式二: 手动安装

### 1. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制示例配置
copy .env.example .env   # Windows
cp .env.example .env     # Linux/Mac

# 编辑.env文件,根据需要修改配置
```

### 3. 启动服务

```bash
python main.py
```

或使用uvicorn:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 访问系统

服务启动后:

- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **系统统计**: http://localhost:8000/stats

## 测试系统

在另一个终端窗口运行测试脚本:

```bash
# 先确保服务已启动
python test_client.py
```

## API使用示例

### 1. 创建任务

```bash
curl -X POST "http://localhost:8000/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "data_collection",
    "priority": "high",
    "input_data": {
      "source": "web",
      "url": "https://example.com"
    },
    "required_capabilities": ["data_collection"]
  }'
```

### 2. 查询任务

```bash
curl "http://localhost:8000/tasks/{task_id}"
```

### 3. 查看Agent

```bash
curl "http://localhost:8000/agents"
```

## 常见问题

### Q: Redis连接失败怎么办?
A: 系统会自动切换到内存版消息总线,无需Redis即可运行。如需完整功能,安装Redis:
```bash
docker run -d -p 6379:6379 redis:latest
```

### Q: 如何修改端口?
A: 编辑`.env`文件,修改`API_PORT`参数。

### Q: 如何添加新的Agent?
A: 在`main.py`的`start_example_agents()`函数中添加新的Agent实例。

### Q: 数据库在哪里?
A: 默认使用SQLite,数据库文件为`agent_system.db`,自动创建。

## 下一步

- 阅读 [README.md](README.md) 了解完整功能
- 查看 [API文档](http://localhost:8000/docs) 探索所有接口
- 参考 `test_client.py` 学习如何使用API
- 查看 `agent.py` 了解如何创建自定义Agent

## 技术支持

如有问题,请查看:
1. 日志文件: `agent_system.log`
2. 控制台输出
3. README.md 故障排除章节
