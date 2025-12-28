"""
API 路由定义
"""
import asyncio
from pathlib import Path
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse

from app.api.schemas import (
    GenerateImageRequest,
    TaskResponse,
    StatusResponse,
    ResultResponse,
    ErrorResponse,
    HealthResponse
)
from app.services.rule_generator import generate_rules, create_task_description, validate_rules
from app.services.cursor_agent import call_cursor_agent, check_cursor_agent_available
from app.services.task_manager import task_manager
from app.services.image_generator import generate_and_save_image
from app.utils.validators import validate_generate_request
from app.utils.file_handler import move_image, get_image_url
from app.utils.logger import logger
from app.config.settings import (
    GENERATED_IMAGES_DIR,
    TEMP_DIR,
    OPENAI_API_KEY
)

router = APIRouter(prefix="/api", tags=["API"])


def process_image_generation_task(task_id: str, rules: Dict[str, Any]):
    """
    后台任务：处理图像生成
    
    Args:
        task_id: 任务ID
        rules: 生成规则
    """
    try:
        # 更新任务状态为处理中
        task_manager.update_task_status(task_id, "processing", progress=10)
        
        # 1. 生成任务描述
        task_description = create_task_description(rules)
        logger.info(f"任务 {task_id}: 任务描述已生成")
        task_manager.update_task_status(task_id, "processing", progress=20)
        
        # 2. 调用 cursor-agent
        logger.info(f"任务 {task_id}: 开始调用 cursor-agent")
        success, cursor_result, error = call_cursor_agent(task_description)
        
        if not success:
            logger.error(f"任务 {task_id}: cursor-agent 调用失败 - {error}")
            task_manager.update_task_status(task_id, "failed", error=error)
            return
        
        task_manager.update_task_status(task_id, "processing", progress=60)
        logger.info(f"任务 {task_id}: cursor-agent 执行完成")
        
        # 3. 处理 cursor-agent 返回的结果
        if cursor_result and cursor_result.get("status") == "success":
            # cursor-agent 已经完成了图像生成
            image_path = cursor_result.get("image_path")
            enhanced_prompt = cursor_result.get("enhanced_prompt", rules["original_prompt"])
            
            if image_path and Path(image_path).exists():
                # 移动文件到最终目录
                final_path = GENERATED_IMAGES_DIR / f"{task_id}.png"
                move_image(Path(image_path), final_path)
                image_url = get_image_url(final_path)
                
                # 构建结果
                result = {
                    "original_prompt": rules["original_prompt"],
                    "enhanced_prompt": enhanced_prompt,
                    "image_url": image_url,
                    "image_path": str(final_path),
                    "generation_time": cursor_result.get("generation_time"),
                    "style": rules["generation_rules"]["style"],
                    "size": rules["generation_rules"]["size"]
                }
                
                task_manager.update_task_status(task_id, "completed", result=result, progress=100)
                logger.info(f"任务 {task_id}: 完成")
            else:
                error_msg = "cursor-agent 返回的图片路径无效"
                logger.error(f"任务 {task_id}: {error_msg}")
                task_manager.update_task_status(task_id, "failed", error=error_msg)
        else:
            # cursor-agent 失败，尝试直接调用图像生成 API
            logger.warning(f"任务 {task_id}: cursor-agent 未返回有效结果，尝试直接调用 API")
            
            # 使用优化后的提示词（如果有），否则使用原始提示词
            enhanced_prompt = cursor_result.get("enhanced_prompt") if cursor_result else rules["original_prompt"]
            
            # 直接调用图像生成 API
            save_path = TEMP_DIR / f"{task_id}.png"
            success, result, error = generate_and_save_image(
                enhanced_prompt,
                rules["generation_rules"]["size"],
                rules["generation_rules"]["quality"],
                save_path,
                OPENAI_API_KEY
            )
            
            if success and result:
                # 移动文件到最终目录
                final_path = GENERATED_IMAGES_DIR / f"{task_id}.png"
                move_image(save_path, final_path)
                image_url = get_image_url(final_path)
                
                result["image_url"] = image_url
                result["image_path"] = str(final_path)
                result["original_prompt"] = rules["original_prompt"]
                result["style"] = rules["generation_rules"]["style"]
                
                task_manager.update_task_status(task_id, "completed", result=result, progress=100)
                logger.info(f"任务 {task_id}: 完成（直接调用 API）")
            else:
                error_msg = error or "图像生成失败"
                logger.error(f"任务 {task_id}: {error_msg}")
                task_manager.update_task_status(task_id, "failed", error=error_msg)
                
    except Exception as e:
        error_msg = f"处理任务时发生异常: {str(e)}"
        logger.error(f"任务 {task_id}: {error_msg}", exc_info=True)
        task_manager.update_task_status(task_id, "failed", error=error_msg)


@router.post("/generate", response_model=TaskResponse)
async def generate_image(
    request: GenerateImageRequest,
    background_tasks: BackgroundTasks
):
    """
    提交图像生成任务
    
    - **prompt**: 图像生成提示词（必需）
    - **style**: 图像风格（可选）
    - **size**: 图像尺寸（可选）
    - **quality**: 图像质量（可选）
    """
    try:
        # 1. 验证输入
        is_valid, error, validated_params = validate_generate_request(
            request.prompt,
            request.style,
            request.size,
            request.quality
        )
        
        if not is_valid:
            raise HTTPException(status_code=400, detail=error)
        
        # 2. 生成规则
        rules = generate_rules(
            validated_params["prompt"],
            validated_params["style"],
            validated_params["size"],
            validated_params["quality"]
        )
        
        # 3. 验证规则
        is_valid, error = validate_rules(rules)
        if not is_valid:
            raise HTTPException(status_code=500, detail=f"规则生成失败: {error}")
        
        task_id = rules["task_id"]
        
        # 4. 创建任务
        task_manager.create_task(task_id, {
            "original_prompt": validated_params["prompt"],
            "style": validated_params["style"],
            "size": validated_params["size"],
            "quality": validated_params["quality"]
        })
        
        # 5. 提交后台任务
        background_tasks.add_task(process_image_generation_task, task_id, rules)
        
        return TaskResponse(
            task_id=task_id,
            status="pending",
            message="任务已提交，正在处理中..."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"提交任务时出错: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@router.get("/status/{task_id}", response_model=StatusResponse)
async def get_task_status(task_id: str):
    """
    查询任务状态
    
    - **task_id**: 任务ID
    """
    status = task_manager.get_task_status(task_id)
    
    if not status:
        raise HTTPException(status_code=404, detail=f"任务不存在: {task_id}")
    
    return StatusResponse(**status)


@router.get("/result/{task_id}", response_model=ResultResponse)
async def get_task_result(task_id: str):
    """
    获取任务结果
    
    - **task_id**: 任务ID
    """
    result = task_manager.get_task_result(task_id)
    
    if not result:
        # 检查任务是否存在
        task = task_manager.get_task(task_id)
        if not task:
            raise HTTPException(status_code=404, detail=f"任务不存在: {task_id}")
        
        # 任务存在但未完成
        raise HTTPException(
            status_code=400, 
            detail=f"任务尚未完成，当前状态: {task['status']}"
        )
    
    return ResultResponse(**result)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    健康检查接口
    
    检查服务状态和 cursor-agent 可用性
    """
    is_available, version = check_cursor_agent_available()
    
    return HealthResponse(
        status="healthy" if is_available else "degraded",
        cursor_agent_available=is_available,
        cursor_agent_version=version if is_available else None
    )

