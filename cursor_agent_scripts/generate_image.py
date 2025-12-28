"""
图像生成脚本
由 cursor-agent 执行，负责调用图像生成 API
"""
import os
import sys
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional

# 尝试导入 OpenAI（如果可用）
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("警告: OpenAI 库未安装，将无法调用 API", file=sys.stderr)


def enhance_prompt(original_prompt: str, style: str) -> str:
    """
    优化提示词（基础版本）
    在实际使用中，cursor-agent 可以使用其 AI 能力进行更智能的优化
    
    Args:
        original_prompt: 原始提示词
        style: 风格
        
    Returns:
        优化后的提示词
    """
    style_keywords = {
        "anime": "anime style, kawaii, vibrant colors, clean lines, detailed",
        "realistic": "photorealistic, highly detailed, professional photography, sharp focus",
        "watercolor": "watercolor painting, soft colors, artistic, flowing brushstrokes",
        "oil-painting": "oil painting, classical art, rich textures, museum quality",
        "sketch": "pencil sketch, black and white, detailed line art, artistic",
        "digital-art": "digital art, modern, creative, high quality, detailed",
        "3d-render": "3D render, CGI, professional, detailed, realistic lighting",
        "photography": "professional photography, high resolution, sharp focus, natural lighting"
    }
    
    keywords = style_keywords.get(style.lower(), "high quality, detailed")
    enhanced = f"{original_prompt}, {keywords}, masterpiece, best quality"
    
    return enhanced


def call_dalle_api(prompt: str, size: str, quality: str, api_key: str) -> Dict[str, Any]:
    """
    调用 DALL-E API 生成图像
    
    Args:
        prompt: 提示词
        size: 尺寸
        quality: 质量
        api_key: API 密钥
        
    Returns:
        包含图片 URL 的字典
    """
    if not OPENAI_AVAILABLE:
        raise ImportError("OpenAI 库未安装，无法调用 API")
    
    if not api_key:
        raise ValueError("API Key 未提供")
    
    client = OpenAI(api_key=api_key)
    
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size=size,
        quality=quality,
        n=1
    )
    
    return {
        "url": response.data[0].url,
        "revised_prompt": getattr(response.data[0], 'revised_prompt', None)
    }


def download_image(url: str, save_path: Path) -> bool:
    """
    下载图片到指定路径
    
    Args:
        url: 图片 URL
        save_path: 保存路径
        
    Returns:
        是否成功
    """
    try:
        import urllib.request
        
        # 确保目录存在
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 下载图片
        urllib.request.urlretrieve(url, str(save_path))
        
        # 验证文件
        if save_path.exists() and save_path.stat().st_size > 0:
            return True
        return False
        
    except Exception as e:
        print(f"下载图片失败: {e}", file=sys.stderr)
        return False


def main():
    """
    主函数
    从环境变量或命令行参数读取配置
    """
    start_time = time.time()
    
    # 从环境变量读取配置
    prompt = os.getenv("PROMPT", "")
    style = os.getenv("STYLE", "realistic")
    size = os.getenv("SIZE", "1024x1024")
    quality = os.getenv("QUALITY", "standard")
    api_key = os.getenv("OPENAI_API_KEY", "")
    task_id = os.getenv("TASK_ID", "unknown")
    save_path_str = os.getenv("SAVE_PATH", f"/tmp/generated_images/{task_id}.png")
    
    # 如果环境变量为空，尝试从命令行参数读取
    if not prompt and len(sys.argv) > 1:
        try:
            config = json.loads(sys.argv[1])
            prompt = config.get("prompt", "")
            style = config.get("style", style)
            size = config.get("size", size)
            quality = config.get("quality", quality)
            api_key = config.get("api_key", api_key)
            task_id = config.get("task_id", task_id)
            save_path_str = config.get("save_path", save_path_str)
        except (json.JSONDecodeError, IndexError):
            pass
    
    if not prompt:
        result = {
            "status": "error",
            "error": "提示词未提供"
        }
        print(json.dumps(result))
        sys.exit(1)
    
    if not api_key:
        result = {
            "status": "error",
            "error": "API Key 未提供"
        }
        print(json.dumps(result))
        sys.exit(1)
    
    try:
        # 1. 优化提示词
        enhanced_prompt = enhance_prompt(prompt, style)
        
        # 2. 调用 DALL-E API
        api_result = call_dalle_api(enhanced_prompt, size, quality, api_key)
        image_url = api_result["url"]
        revised_prompt = api_result.get("revised_prompt", enhanced_prompt)
        
        # 3. 下载图片
        save_path = Path(save_path_str)
        download_success = download_image(image_url, save_path)
        
        if not download_success:
            result = {
                "status": "error",
                "error": "图片下载失败"
            }
            print(json.dumps(result))
            sys.exit(1)
        
        # 4. 计算耗时
        generation_time = time.time() - start_time
        
        # 5. 返回结果
        result = {
            "task_id": task_id,
            "status": "success",
            "enhanced_prompt": revised_prompt,
            "image_path": str(save_path),
            "image_url": image_url,
            "generation_time": round(generation_time, 2)
        }
        
        print(json.dumps(result, ensure_ascii=False))
        
    except Exception as e:
        result = {
            "task_id": task_id,
            "status": "error",
            "error": str(e)
        }
        print(json.dumps(result))
        sys.exit(1)


if __name__ == "__main__":
    main()

