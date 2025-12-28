"""
输入验证工具模块
"""
from typing import Optional
from app.config.settings import (
    MAX_PROMPT_LENGTH,
    MIN_PROMPT_LENGTH,
    ALLOWED_STYLES,
    ALLOWED_SIZES,
    ALLOWED_QUALITIES
)
from app.utils.logger import logger


def validate_prompt(prompt: str) -> tuple[bool, Optional[str]]:
    """
    验证提示词
    
    Args:
        prompt: 提示词
        
    Returns:
        (是否有效, 错误信息)
    """
    if not prompt:
        return False, "提示词不能为空"
    
    prompt = prompt.strip()
    
    if len(prompt) < MIN_PROMPT_LENGTH:
        return False, f"提示词长度不能少于 {MIN_PROMPT_LENGTH} 个字符"
    
    if len(prompt) > MAX_PROMPT_LENGTH:
        return False, f"提示词长度不能超过 {MAX_PROMPT_LENGTH} 个字符"
    
    # 敏感词过滤（可选，这里只是示例）
    # sensitive_words = ["xxx", "yyy"]
    # if any(word in prompt.lower() for word in sensitive_words):
    #     return False, "提示词包含敏感内容"
    
    return True, None


def validate_style(style: Optional[str]) -> tuple[bool, Optional[str], str]:
    """
    验证风格参数
    
    Args:
        style: 风格名称
        
    Returns:
        (是否有效, 错误信息, 最终风格值)
    """
    if not style:
        # 使用默认风格
        return True, None, "realistic"
    
    style = style.lower().strip()
    
    if style not in ALLOWED_STYLES:
        return False, f"不支持的风格: {style}。支持的风格: {', '.join(ALLOWED_STYLES)}", "realistic"
    
    return True, None, style


def validate_size(size: Optional[str]) -> tuple[bool, Optional[str], str]:
    """
    验证尺寸参数
    
    Args:
        size: 尺寸字符串（如 "1024x1024"）
        
    Returns:
        (是否有效, 错误信息, 最终尺寸值)
    """
    if not size:
        # 使用默认尺寸
        return True, None, "1024x1024"
    
    size = size.strip()
    
    if size not in ALLOWED_SIZES:
        return False, f"不支持的尺寸: {size}。支持的尺寸: {', '.join(ALLOWED_SIZES)}", "1024x1024"
    
    return True, None, size


def validate_quality(quality: Optional[str]) -> tuple[bool, Optional[str], str]:
    """
    验证质量参数
    
    Args:
        quality: 质量选项
        
    Returns:
        (是否有效, 错误信息, 最终质量值)
    """
    if not quality:
        # 使用默认质量
        return True, None, "standard"
    
    quality = quality.lower().strip()
    
    if quality not in ALLOWED_QUALITIES:
        return False, f"不支持的质量选项: {quality}。支持的质量: {', '.join(ALLOWED_QUALITIES)}", "standard"
    
    return True, None, quality


def validate_generate_request(prompt: str, style: Optional[str] = None, 
                             size: Optional[str] = None, quality: Optional[str] = None) -> tuple[bool, Optional[str], dict]:
    """
    验证完整的生成请求
    
    Args:
        prompt: 提示词
        style: 风格
        size: 尺寸
        quality: 质量
        
    Returns:
        (是否有效, 错误信息, 验证后的参数字典)
    """
    # 验证提示词
    is_valid, error = validate_prompt(prompt)
    if not is_valid:
        return False, error, {}
    
    # 验证风格
    is_valid, error, final_style = validate_style(style)
    if not is_valid:
        logger.warning(f"风格验证失败，使用默认值: {error}")
    
    # 验证尺寸
    is_valid, error, final_size = validate_size(size)
    if not is_valid:
        logger.warning(f"尺寸验证失败，使用默认值: {error}")
    
    # 验证质量
    is_valid, error, final_quality = validate_quality(quality)
    if not is_valid:
        logger.warning(f"质量验证失败，使用默认值: {error}")
    
    validated_params = {
        "prompt": prompt.strip(),
        "style": final_style,
        "size": final_size,
        "quality": final_quality
    }
    
    return True, None, validated_params

