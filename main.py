"""
项目根入口 - 用于直接运行
"""
from app.main import app
from app.core.config import settings

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",  # 注意这里引用的是当前文件
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
