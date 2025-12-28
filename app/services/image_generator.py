"""
图像生成服务
负责调用外部图像生成 API（如 DALL-E）
"""
import httpx
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from openai import OpenAI
from app.config.settings import OPENAI_API_KEY, DALL_E_MODEL
from app.utils.logger import logger
from app.utils.file_handler import save_image, validate_image_file


def call_dalle_api(prompt: str, size: str = "1024x1024", 
                   quality: str = "standard", 
                   api_key: Optional[str] = None) -> Tuple[bool, Optional[str], str]:
    """
    调用 OpenAI DALL-E API 生成图像
    
    Args:
        prompt: 优化后的提示词
        size: 图像尺寸
        quality: 质量选项 (standard/hd)
        api_key: API 密钥，如果为 None 则使用配置中的密钥
        
    Returns:
        (是否成功, 图片URL, 错误信息)
    """
    if api_key is None:
        api_key = OPENAI_API_KEY
    
    if not api_key:
        return False, None, "OpenAI API Key 未配置"
    
    try:
        logger.info(f"调用 DALL-E API - Size: {size}, Quality: {quality}")
        logger.debug(f"提示词: {prompt[:100]}...")
        
        client = OpenAI(api_key=api_key)
        
        response = client.images.generate(
            model=DALL_E_MODEL,
            prompt=prompt,
            size=size,
            quality=quality,
            n=1
        )
        
        image_url = response.data[0].url
        revised_prompt = getattr(response.data[0], 'revised_prompt', None)
        
        logger.info(f"DALL-E API 调用成功 - URL: {image_url[:50]}...")
        if revised_prompt:
            logger.debug(f"API 修订后的提示词: {revised_prompt[:100]}...")
        
        return True, image_url, ""
        
    except Exception as e:
        error_msg = f"DALL-E API 调用失败: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return False, None, error_msg


def download_image(image_url: str, save_path: Path) -> Tuple[bool, Optional[Path], str]:
    """
    从 URL 下载图片并保存
    
    Args:
        image_url: 图片 URL
        save_path: 保存路径
        
    Returns:
        (是否成功, 保存的文件路径, 错误信息)
    """
    try:
        logger.info(f"开始下载图片: {image_url[:50]}...")
        
        # 使用 httpx 下载（支持异步）
        with httpx.Client(timeout=30.0) as client:
            response = client.get(image_url)
            response.raise_for_status()
            
            # 保存图片
            image_data = response.content
            file_path = save_image(image_data, save_path.name, save_path.parent)
            
            # 验证文件
            if not validate_image_file(file_path):
                return False, None, "下载的图片文件无效"
            
            logger.info(f"图片下载成功: {file_path}")
            return True, file_path, ""
            
    except httpx.HTTPError as e:
        error_msg = f"下载图片时 HTTP 错误: {str(e)}"
        logger.error(error_msg)
        return False, None, error_msg
    except Exception as e:
        error_msg = f"下载图片时出错: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return False, None, error_msg


def generate_and_save_image(prompt: str, size: str, quality: str,
                            save_path: Path,
                            api_key: Optional[str] = None) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """
    生成图像并保存到指定路径（完整流程）
    
    Args:
        prompt: 提示词
        size: 尺寸
        quality: 质量
        save_path: 保存路径
        api_key: API 密钥
        
    Returns:
        (是否成功, 结果字典, 错误信息)
    """
    # 1. 调用 API 生成图像
    success, image_url, error = call_dalle_api(prompt, size, quality, api_key)
    if not success:
        return False, None, error
    
    # 2. 下载图片
    success, file_path, error = download_image(image_url, save_path)
    if not success:
        return False, None, error
    
    # 3. 返回结果
    result = {
        "image_url": image_url,
        "image_path": str(file_path),
        "enhanced_prompt": prompt,
        "size": size,
        "quality": quality
    }
    
    return True, result, ""

