"""
多智能体系统测试脚本
演示如何使用API创建任务、查询状态等
"""
import httpx
import asyncio
import json
from typing import Dict


class AgentSystemClient:
    """多智能体系统客户端"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=base_url)
    
    async def close(self):
        await self.client.aclose()
    
    async def create_task(self, task_type: str, input_data: Dict, 
                         priority: str = "normal", timeout: int = 300,
                         required_capabilities: list = None) -> Dict:
        """创建任务"""
        data = {
            "task_type": task_type,
            "priority": priority,
            "input_data": input_data,
            "timeout": timeout,
            "required_capabilities": required_capabilities or []
        }
        
        response = await self.client.post("/tasks", json=data)
        return response.json()
    
    async def get_task(self, task_id: str) -> Dict:
        """获取任务状态"""
        response = await self.client.get(f"/tasks/{task_id}")
        return response.json()
    
    async def list_tasks(self, status: str = None, limit: int = 50) -> Dict:
        """列出任务"""
        params = {"limit": limit}
        if status:
            params["status"] = status
        
        response = await self.client.get("/tasks", params=params)
        return response.json()
    
    async def list_agents(self) -> Dict:
        """列出所有Agent"""
        response = await self.client.get("/agents")
        return response.json()
    
    async def get_agent(self, agent_id: str) -> Dict:
        """获取Agent详情"""
        response = await self.client.get(f"/agents/{agent_id}")
        return response.json()
    
    async def get_stats(self) -> Dict:
        """获取系统统计"""
        response = await self.client.get("/stats")
        return response.json()
    
    async def health_check(self) -> Dict:
        """健康检查"""
        response = await self.client.get("/health")
        return response.json()


async def test_system():
    """测试多智能体系统"""
    client = AgentSystemClient()
    
    try:
        print("=" * 60)
        print("多智能体系统测试")
        print("=" * 60)
        
        # 1. 健康检查
        print("\n[1] 健康检查...")
        health = await client.health_check()
        print(f"✓ 系统状态: {health['status']}")
        print(f"  时间戳: {health['timestamp']}")
        
        # 2. 查看系统统计
        print("\n[2] 系统统计...")
        stats = await client.get_stats()
        print(f"✓ 任务总数: {stats['tasks']['total']}")
        print(f"  待处理: {stats['tasks']['pending']}")
        print(f"  运行中: {stats['tasks']['running']}")
        print(f"  已完成: {stats['tasks']['completed']}")
        print(f"  失败: {stats['tasks']['failed']}")
        print(f"✓ Agent总数: {stats['agents']['total']}")
        print(f"  活跃: {stats['agents']['active']}")
        
        # 3. 查看Agent列表
        print("\n[3] Agent列表...")
        agents = await client.list_agents()
        print(f"✓ 找到 {agents['total']} 个Agent:")
        for agent in agents['agents']:
            print(f"  - {agent['name']} ({agent['agent_id']})")
            print(f"    类型: {agent['type']}, 状态: {agent['status']}")
            print(f"    能力: {', '.join(agent['capabilities'])}")
        
        # 4. 创建数据采集任务
        print("\n[4] 创建数据采集任务...")
        task1 = await client.create_task(
            task_type="data_collection",
            input_data={
                "source": "web",
                "url": "https://example.com",
                "target_data": "product_info"
            },
            priority="high",
            required_capabilities=["data_collection"]
        )
        print(f"✓ 任务创建成功: {task1['task_id']}")
        print(f"  状态: {task1['status']}")
        
        # 5. 创建数据处理任务
        print("\n[5] 创建数据处理任务...")
        task2 = await client.create_task(
            task_type="data_processing",
            input_data={
                "data": {"raw_data": [1, 2, 3, 4, 5]},
                "operation": "clean",
                "remove_nulls": True
            },
            priority="normal",
            required_capabilities=["data_processing"]
        )
        print(f"✓ 任务创建成功: {task2['task_id']}")
        
        # 6. 创建数据分析任务
        print("\n[6] 创建数据分析任务...")
        task3 = await client.create_task(
            task_type="analysis",
            input_data={
                "dataset": "sales_data_2024",
                "analysis_type": "trend_analysis",
                "metrics": ["revenue", "growth_rate"]
            },
            priority="high",
            required_capabilities=["data_analysis"]
        )
        print(f"✓ 任务创建成功: {task3['task_id']}")
        
        # 7. 查询任务状态
        print("\n[7] 查询任务状态...")
        await asyncio.sleep(2)  # 等待任务处理
        
        task_status = await client.get_task(task1['task_id'])
        print(f"✓ 任务 {task1['task_id']} 状态:")
        print(f"  类型: {task_status['task_type']}")
        print(f"  状态: {task_status['status']}")
        print(f"  分配给: {task_status.get('assigned_agent', 'N/A')}")
        
        # 8. 列出所有任务
        print("\n[8] 所有任务列表...")
        all_tasks = await client.list_tasks(limit=10)
        print(f"✓ 最近 {len(all_tasks['tasks'])} 个任务:")
        for task in all_tasks['tasks']:
            print(f"  - {task['task_id']}: {task['task_type']} [{task['status']}]")
        
        # 9. 再次查看系统统计
        print("\n[9] 更新后的系统统计...")
        updated_stats = await client.get_stats()
        print(f"✓ 任务总数: {updated_stats['tasks']['total']}")
        print(f"  待处理: {updated_stats['tasks']['pending']}")
        print(f"  运行中: {updated_stats['tasks']['running']}")
        
        print("\n" + "=" * 60)
        print("测试完成!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await client.close()


if __name__ == "__main__":
    print("正在启动测试...\n")
    print("提示: 确保多智能体系统已启动 (python main.py)")
    print("按Enter键开始测试...")
    input()
    
    asyncio.run(test_system())
