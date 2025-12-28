"""
规则生成服务
负责根据用户输入生成完整的生成规则
"""
import uuid
from typing import Dict, Any
from datetime import datetime
from app.config.settings import (
    OPENAI_API_KEY,
    DALL_E_MODEL,
    CURSOR_AGENT_MODEL,
    ALLOWED_STYLES,
    ALLOWED_SIZES,
    ALLOWED_QUALITIES
)
from app.utils.logger import logger


def generate_rules(prompt: str, style: str, size: str, quality: str) -> Dict[str, Any]:
    """
    生成完整的图像生成规则对象
    
    Args:
        prompt: 用户输入的提示词
        style: 风格
        size: 尺寸
        quality: 质量
        
    Returns:
        规则对象字典
    """
    task_id = str(uuid.uuid4())
    
    rules = {
        "task_id": task_id,
        "original_prompt": prompt,
        "generation_rules": {
            "style": style,
            "size": size,
            "quality": quality,
            "enhance_prompt": True,
            "add_style_keywords": True,
            "optimize_for_api": "dalle3"
        },
        "api_config": {
            "provider": "dalle3",
            "api_key": OPENAI_API_KEY,
            "model": DALL_E_MODEL
        },
        "output_config": {
            "save_path_template": "/tmp/generated_images/{task_id}.png",
            "final_path_template": "app/static/generated/{task_id}.png",
            "return_format": "url"
        },
        "cursor_agent_config": {
            "model": CURSOR_AGENT_MODEL,
            "timeout": 120
        },
        "created_at": datetime.now().isoformat()
    }
    
    logger.info(f"生成规则完成 - Task ID: {task_id}, Prompt: {prompt[:50]}...")
    return rules


def create_task_description(rules: Dict[str, Any]) -> str:
    """
    将规则对象转换为 cursor-agent 可理解的任务描述文本
    
    Args:
        rules: 规则对象
        
    Returns:
        任务描述文本
    """
    task_id = rules["task_id"]
    original_prompt = rules["original_prompt"]
    style = rules["generation_rules"]["style"]
    size = rules["generation_rules"]["size"]
    quality = rules["generation_rules"]["quality"]
    api_key = rules["api_config"]["api_key"]
    model = rules["api_config"]["model"]
    save_path = rules["output_config"]["save_path_template"].format(task_id=task_id)
    
    task_description = f"""
请帮我完成图像生成任务：

任务ID: {task_id}

1. 原始提示词: "{original_prompt}"
2. 应用风格: {style}（{get_style_description(style)}）
3. 生成尺寸: {size}
4. 质量要求: {quality}

请执行以下步骤：

步骤1 - 提示词优化：
使用你的 AI 能力优化和扩展提示词，添加与 {style} 风格相关的关键词，确保提示词：
- 清晰描述图像内容
- 包含风格特征
- 符合 DALL-E API 的要求
- 长度适中（不超过 1000 字符）

步骤2 - 调用图像生成 API：
使用以下配置调用 OpenAI DALL-E API：
- API Key: {api_key[:10]}...（已配置）
- Model: {model}
- Size: {size}
- Quality: {quality}
- Prompt: 使用优化后的提示词

步骤3 - 保存结果：
- 将生成的图片保存到: {save_path}
- 确保文件格式为 PNG
- 验证文件完整性

步骤4 - 返回结果：
返回 JSON 格式的结果，包含以下字段：
{{
    "task_id": "{task_id}",
    "enhanced_prompt": "优化后的提示词",
    "image_path": "{save_path}",
    "image_url": "API返回的图片URL（如果有）",
    "generation_time": 生成耗时（秒）,
    "status": "success"
}}

如果任何步骤失败，返回错误信息：
{{
    "task_id": "{task_id}",
    "status": "error",
    "error": "错误描述"
}}
"""
    
    return task_description.strip()


def get_style_description(style: str) -> str:
    """
    获取风格的描述文本
    
    Args:
        style: 风格名称
        
    Returns:
        风格描述
    """
    descriptions = {
        "anime": "动漫风格，色彩鲜艳，线条清晰",
        "realistic": "写实风格，细节丰富，真实感强",
        "watercolor": "水彩画风格，柔和渐变，艺术感强",
        "oil-painting": "油画风格，厚重质感，经典艺术",
        "sketch": "素描风格，黑白线条，简洁明了",
        "digital-art": "数字艺术风格，现代感强，创意丰富",
        "3d-render": "3D渲染风格，立体感强，细节精致",
        "photography": "摄影风格，真实自然，光影效果"
    }
    return descriptions.get(style, "通用风格")


def validate_rules(rules: Dict[str, Any]) -> tuple[bool, str]:
    """
    验证规则对象的有效性
    
    Args:
        rules: 规则对象
        
    Returns:
        (是否有效, 错误信息)
    """
    # 检查必填字段
    required_fields = ["task_id", "original_prompt", "generation_rules", "api_config"]
    for field in required_fields:
        if field not in rules:
            return False, f"缺少必填字段: {field}"
    
    # 检查 API 配置
    if not rules["api_config"].get("api_key"):
        return False, "API Key 未配置"
    
    # 检查生成规则
    gen_rules = rules["generation_rules"]
    if gen_rules.get("style") not in ALLOWED_STYLES:
        return False, f"不支持的风格: {gen_rules.get('style')}"
    
    if gen_rules.get("size") not in ALLOWED_SIZES:
        return False, f"不支持的尺寸: {gen_rules.get('size')}"
    
    if gen_rules.get("quality") not in ALLOWED_QUALITIES:
        return False, f"不支持的质量: {gen_rules.get('quality')}"
    
    return True, ""

