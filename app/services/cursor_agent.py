"""
cursor-agent 调用封装
负责调用 cursor-agent 执行图像生成任务
"""
import json
import subprocess
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from app.config.settings import CURSOR_AGENT_PATH, CURSOR_AGENT_TIMEOUT
from app.utils.logger import logger


def check_cursor_agent_available() -> Tuple[bool, str]:
    """
    检查 cursor-agent 是否可用
    
    Returns:
        (是否可用, 版本信息或错误信息)
    """
    try:
        # 检查 cursor-agent 命令是否存在
        cursor_agent_cmd = shutil.which(CURSOR_AGENT_PATH)
        if not cursor_agent_cmd:
            return False, f"cursor-agent 未找到，请确保已安装并配置 PATH"
        
        # 尝试获取版本信息
        result = subprocess.run(
            [CURSOR_AGENT_PATH, "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            version = result.stdout.strip()
            logger.info(f"cursor-agent 可用，版本: {version}")
            return True, version
        else:
            return False, f"cursor-agent 执行失败: {result.stderr}"
            
    except subprocess.TimeoutExpired:
        return False, "cursor-agent 响应超时"
    except Exception as e:
        logger.error(f"检查 cursor-agent 时出错: {e}")
        return False, f"检查失败: {str(e)}"


def call_cursor_agent(task_description: str, timeout: Optional[int] = None) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """
    调用 cursor-agent 执行任务
    
    Args:
        task_description: 任务描述文本
        timeout: 超时时间（秒），默认使用配置值
        
    Returns:
        (是否成功, 结果字典, 错误信息)
    """
    if timeout is None:
        timeout = CURSOR_AGENT_TIMEOUT
    
    try:
        logger.info("开始调用 cursor-agent...")
        
        # 准备命令
        cmd = [
            CURSOR_AGENT_PATH,
            "-p", task_description,
            "--output-format", "text"
        ]
        
        logger.debug(f"执行命令: {' '.join(cmd[:2])}... (任务描述已包含)")
        
        # 执行命令
        result = subprocess.run(
            cmd,
            input=task_description,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding='utf-8',
            errors='replace'
        )
        
        # 检查返回码
        if result.returncode != 0:
            error_msg = result.stderr or result.stdout or "未知错误"
            logger.error(f"cursor-agent 执行失败 (返回码: {result.returncode}): {error_msg}")
            return False, None, error_msg
        
        # 解析输出
        output = result.stdout.strip()
        logger.debug(f"cursor-agent 输出: {output[:200]}...")
        
        # 尝试从输出中提取 JSON
        result_data = extract_json_from_output(output)
        
        if result_data:
            logger.info("cursor-agent 执行成功")
            return True, result_data, ""
        else:
            # 如果没有找到 JSON，尝试解析文本输出
            logger.warning("未找到 JSON 格式的结果，尝试解析文本输出")
            # 这里可以根据实际情况处理文本输出
            return False, None, "无法解析 cursor-agent 的输出结果"
            
    except subprocess.TimeoutExpired:
        error_msg = f"cursor-agent 执行超时（超过 {timeout} 秒）"
        logger.error(error_msg)
        return False, None, error_msg
    except Exception as e:
        error_msg = f"调用 cursor-agent 时出错: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return False, None, error_msg


def extract_json_from_output(output: str) -> Optional[Dict[str, Any]]:
    """
    从 cursor-agent 的输出中提取 JSON 数据
    
    Args:
        output: cursor-agent 的输出文本
        
    Returns:
        解析后的 JSON 字典，如果解析失败返回 None
    """
    try:
        # 尝试直接解析整个输出
        return json.loads(output)
    except json.JSONDecodeError:
        pass
    
    # 尝试查找 JSON 代码块
    import re
    json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
    matches = re.findall(json_pattern, output, re.DOTALL)
    
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    # 尝试查找大括号包裹的 JSON
    brace_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    matches = re.findall(brace_pattern, output, re.DOTALL)
    
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    return None


def call_cursor_agent_with_script(script_path: Path, args: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """
    通过执行 Python 脚本的方式调用 cursor-agent
    
    Args:
        script_path: 脚本文件路径
        args: 传递给脚本的参数
        
    Returns:
        (是否成功, 结果字典, 错误信息)
    """
    try:
        # 将参数写入临时 JSON 文件
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(args, f, ensure_ascii=False)
            temp_json = f.name
        
        try:
            # 让 cursor-agent 执行脚本
            task_description = f"""
请执行以下 Python 脚本并返回结果：

脚本路径: {script_path}
参数文件: {temp_json}

请读取参数文件，执行脚本，并将结果以 JSON 格式返回。
"""
            
            success, result, error = call_cursor_agent(task_description)
            return success, result, error
            
        finally:
            # 清理临时文件
            Path(temp_json).unlink(missing_ok=True)
            
    except Exception as e:
        error_msg = f"通过脚本调用 cursor-agent 时出错: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return False, None, error_msg

