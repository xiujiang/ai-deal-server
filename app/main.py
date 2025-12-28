"""
FastAPI 应用入口
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.config.settings import (
    API_TITLE,
    API_VERSION,
    API_DESCRIPTION,
    STATIC_DIR,
    GENERATED_IMAGES_DIR
)
from app.api.routes import router
from app.utils.logger import logger

# 创建 FastAPI 应用
app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
app.include_router(router)

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
async def read_root():
    """
    返回前端页面
    """
    try:
        template_path = Path(__file__).parent / "templates" / "index.html"
        if template_path.exists():
            with open(template_path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            return """
            <html>
                <head><title>AI图像生成服务</title></head>
                <body>
                    <h1>AI图像生成服务</h1>
                    <p>服务运行正常！</p>
                    <p><a href="/docs">查看 API 文档</a></p>
                </body>
            </html>
            """
    except Exception as e:
        logger.error(f"加载前端页面失败: {e}")
        return f"<html><body><h1>错误</h1><p>{str(e)}</p></body></html>"


@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    logger.info("=" * 50)
    logger.info("AI图像生成服务启动")
    logger.info(f"版本: {API_VERSION}")
    logger.info("=" * 50)
    
    # 确保必要的目录存在
    GENERATED_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"静态文件目录: {STATIC_DIR}")
    logger.info(f"生成图片目录: {GENERATED_IMAGES_DIR}")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    logger.info("AI图像生成服务关闭")


if __name__ == "__main__":
    import uvicorn
    from app.config.settings import HOST, PORT
    
    uvicorn.run(
        "app.main:app",
        host=HOST,
        port=PORT,
        reload=True
    )

