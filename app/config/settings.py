"""
应用配置管理
从环境变量读取配置，提供默认值
"""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

# 项目根目录
BASE_DIR = Path(__file__).parent.parent.parent

# API 配置
API_TITLE = "AI图像生成服务"
API_VERSION = "0.1.0"
API_DESCRIPTION = "基于 cursor-agent 的 AI 图像生成 API 服务"

# 服务器配置
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# 外部 API 配置
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DALL_E_MODEL = os.getenv("DALL_E_MODEL", "dall-e-3")

# cursor-agent 配置
CURSOR_AGENT_PATH = os.getenv("CURSOR_AGENT_PATH", "cursor-agent")
CURSOR_AGENT_MODEL = os.getenv("CURSOR_AGENT_MODEL", "gpt-4")
CURSOR_AGENT_TIMEOUT = int(os.getenv("CURSOR_AGENT_TIMEOUT", 120))  # 秒

# 文件存储配置
STATIC_DIR = BASE_DIR / "app" / "static"
GENERATED_IMAGES_DIR = STATIC_DIR / "generated"
TEMP_DIR = BASE_DIR / "tmp"
LOGS_DIR = BASE_DIR / "logs"

# 确保目录存在
GENERATED_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# 图片访问 URL 基础路径
IMAGE_BASE_URL = os.getenv("IMAGE_BASE_URL", "/static/generated")

# 任务管理配置
TASK_TIMEOUT = int(os.getenv("TASK_TIMEOUT", 300))  # 5分钟
MAX_CONCURRENT_TASKS = int(os.getenv("MAX_CONCURRENT_TASKS", 10))

# 输入验证配置
MAX_PROMPT_LENGTH = int(os.getenv("MAX_PROMPT_LENGTH", 500))
MIN_PROMPT_LENGTH = int(os.getenv("MIN_PROMPT_LENGTH", 1))

# 允许的风格列表
ALLOWED_STYLES = [
    "anime", "realistic", "watercolor", "oil-painting",
    "sketch", "digital-art", "3d-render", "photography"
]

# 允许的尺寸列表
ALLOWED_SIZES = [
    "512x512", "1024x1024", "1024x1792", "1792x1024"
]

# 允许的质量选项
ALLOWED_QUALITIES = ["standard", "hd"]

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOGS_DIR / "app.log"
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5

