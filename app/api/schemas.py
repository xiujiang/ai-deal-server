"""
API 数据模型定义
使用 Pydantic 定义请求和响应的数据结构
"""
from typing import Optional
from pydantic import BaseModel, Field, validator


class GenerateImageRequest(BaseModel):
    """生成图像请求模型"""
    prompt: str = Field(..., description="图像生成提示词", min_length=1, max_length=500)
    style: Optional[str] = Field(None, description="图像风格")
    size: Optional[str] = Field(None, description="图像尺寸，如 1024x1024")
    quality: Optional[str] = Field(None, description="图像质量，standard 或 hd")
    
    @validator('prompt')
    def validate_prompt(cls, v):
        """验证提示词"""
        if not v or not v.strip():
            raise ValueError('提示词不能为空')
        return v.strip()
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "一只可爱的小猫",
                "style": "anime",
                "size": "1024x1024",
                "quality": "standard"
            }
        }


class TaskResponse(BaseModel):
    """任务提交响应模型"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    message: str = Field(..., description="响应消息")
    
    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "pending",
                "message": "任务已提交，正在处理中..."
            }
        }


class StatusResponse(BaseModel):
    """任务状态响应模型"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态: pending, processing, completed, failed")
    progress: int = Field(0, description="任务进度 (0-100)", ge=0, le=100)
    created_at: str = Field(..., description="任务创建时间")
    updated_at: str = Field(..., description="任务更新时间")
    completed_at: Optional[str] = Field(None, description="任务完成时间")
    error: Optional[str] = Field(None, description="错误信息")
    
    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "processing",
                "progress": 50,
                "created_at": "2024-01-01T12:00:00",
                "updated_at": "2024-01-01T12:00:30",
                "completed_at": None,
                "error": None
            }
        }


class ImageResult(BaseModel):
    """图像结果模型"""
    original_prompt: str = Field(..., description="原始提示词")
    enhanced_prompt: Optional[str] = Field(None, description="优化后的提示词")
    image_url: str = Field(..., description="图像访问URL")
    image_path: Optional[str] = Field(None, description="图像文件路径")
    generation_time: Optional[float] = Field(None, description="生成耗时（秒）")
    style: Optional[str] = Field(None, description="使用的风格")
    size: Optional[str] = Field(None, description="图像尺寸")


class ResultResponse(BaseModel):
    """任务结果响应模型"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    result: Optional[ImageResult] = Field(None, description="任务结果")
    created_at: str = Field(..., description="任务创建时间")
    completed_at: Optional[str] = Field(None, description="任务完成时间")
    
    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "result": {
                    "original_prompt": "一只可爱的小猫",
                    "enhanced_prompt": "a cute anime-style kitten...",
                    "image_url": "/static/generated/550e8400-e29b-41d4-a716-446655440000.png",
                    "generation_time": 5.2,
                    "style": "anime",
                    "size": "1024x1024"
                },
                "created_at": "2024-01-01T12:00:00",
                "completed_at": "2024-01-01T12:00:05"
            }
        }


class ErrorResponse(BaseModel):
    """错误响应模型"""
    error: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="错误详情")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "提示词不能为空",
                "detail": None
            }
        }


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str = Field(..., description="服务状态")
    cursor_agent_available: bool = Field(..., description="cursor-agent 是否可用")
    cursor_agent_version: Optional[str] = Field(None, description="cursor-agent 版本")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "cursor_agent_available": True,
                "cursor_agent_version": "1.0.0"
            }
        }

