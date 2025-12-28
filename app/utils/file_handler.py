"""
文件处理工具模块
"""
import shutil
from pathlib import Path
from typing import Optional
from app.config.settings import GENERATED_IMAGES_DIR, TEMP_DIR
from app.utils.logger import logger


def ensure_directory(directory: Path) -> Path:
    """
    确保目录存在，如果不存在则创建
    
    Args:
        directory: 目录路径
        
    Returns:
        目录路径
    """
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def save_image(image_data: bytes, filename: str, directory: Path = GENERATED_IMAGES_DIR) -> Path:
    """
    保存图片数据到文件
    
    Args:
        image_data: 图片二进制数据
        filename: 文件名
        directory: 保存目录
        
    Returns:
        保存的文件路径
    """
    ensure_directory(directory)
    file_path = directory / filename
    
    try:
        with open(file_path, 'wb') as f:
            f.write(image_data)
        logger.info(f"图片已保存: {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"保存图片失败: {e}")
        raise


def move_image(source_path: Path, destination_path: Path) -> Path:
    """
    移动图片文件
    
    Args:
        source_path: 源文件路径
        destination_path: 目标文件路径
        
    Returns:
        目标文件路径
    """
    try:
        ensure_directory(destination_path.parent)
        shutil.move(str(source_path), str(destination_path))
        logger.info(f"图片已移动: {source_path} -> {destination_path}")
        return destination_path
    except Exception as e:
        logger.error(f"移动图片失败: {e}")
        raise


def delete_image(file_path: Path) -> bool:
    """
    删除图片文件
    
    Args:
        file_path: 文件路径
        
    Returns:
        是否删除成功
    """
    try:
        if file_path.exists():
            file_path.unlink()
            logger.info(f"图片已删除: {file_path}")
            return True
        return False
    except Exception as e:
        logger.error(f"删除图片失败: {e}")
        return False


def get_image_url(file_path: Path) -> str:
    """
    根据文件路径生成访问 URL
    
    Args:
        file_path: 文件路径
        
    Returns:
        访问 URL
    """
    from app.config.settings import IMAGE_BASE_URL
    
    # 提取相对于 static 目录的路径
    if "static" in str(file_path):
        relative_path = str(file_path).split("static")[-1].replace("\\", "/")
        if not relative_path.startswith("/"):
            relative_path = "/" + relative_path
        return relative_path
    
    # 如果不在 static 目录，使用文件名
    filename = file_path.name
    return f"{IMAGE_BASE_URL}/{filename}"


def validate_image_file(file_path: Path) -> bool:
    """
    验证图片文件是否存在且有效
    
    Args:
        file_path: 文件路径
        
    Returns:
        是否有效
    """
    if not file_path.exists():
        return False
    
    # 检查文件大小（至少 1KB）
    if file_path.stat().st_size < 1024:
        return False
    
    # 检查文件扩展名
    valid_extensions = {'.png', '.jpg', '.jpeg', '.webp'}
    if file_path.suffix.lower() not in valid_extensions:
        return False
    
    return True

