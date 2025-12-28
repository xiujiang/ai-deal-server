"""
任务管理器
负责管理图像生成任务的状态和结果
"""
import time
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from app.config.settings import TASK_TIMEOUT
from app.utils.logger import logger


class TaskManager:
    """
    任务管理器类
    使用内存存储任务状态（生产环境建议使用 Redis）
    """
    
    def __init__(self):
        """初始化任务管理器"""
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.logger = logger
    
    def create_task(self, task_id: str, initial_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        创建新任务
        
        Args:
            task_id: 任务ID
            initial_data: 初始数据
            
        Returns:
            任务对象
        """
        task = {
            "task_id": task_id,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "result": None,
            "error": None,
            "progress": 0,
            **(initial_data or {})
        }
        
        self.tasks[task_id] = task
        self.logger.info(f"创建任务: {task_id}")
        return task
    
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        获取任务信息
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务对象，如果不存在返回 None
        """
        return self.tasks.get(task_id)
    
    def update_task_status(self, task_id: str, status: str, 
                          result: Optional[Dict[str, Any]] = None,
                          error: Optional[str] = None,
                          progress: Optional[int] = None) -> bool:
        """
        更新任务状态
        
        Args:
            task_id: 任务ID
            status: 新状态 (pending, processing, completed, failed)
            result: 任务结果
            error: 错误信息
            progress: 进度 (0-100)
            
        Returns:
            是否更新成功
        """
        if task_id not in self.tasks:
            self.logger.warning(f"尝试更新不存在的任务: {task_id}")
            return False
        
        task = self.tasks[task_id]
        task["status"] = status
        task["updated_at"] = datetime.now().isoformat()
        
        if result is not None:
            task["result"] = result
        
        if error is not None:
            task["error"] = error
        
        if progress is not None:
            task["progress"] = progress
        
        # 如果任务完成或失败，记录完成时间
        if status in ["completed", "failed"]:
            task["completed_at"] = datetime.now().isoformat()
        
        self.logger.info(f"更新任务状态: {task_id} -> {status}")
        return True
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        获取任务状态信息
        
        Args:
            task_id: 任务ID
            
        Returns:
            状态信息字典
        """
        task = self.get_task(task_id)
        if not task:
            return None
        
        return {
            "task_id": task["task_id"],
            "status": task["status"],
            "progress": task.get("progress", 0),
            "created_at": task["created_at"],
            "updated_at": task["updated_at"],
            "completed_at": task.get("completed_at"),
            "error": task.get("error")
        }
    
    def get_task_result(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        获取任务完整结果
        
        Args:
            task_id: 任务ID
            
        Returns:
            完整任务信息，如果不存在或未完成返回 None
        """
        task = self.get_task(task_id)
        if not task:
            return None
        
        if task["status"] != "completed":
            return None
        
        return {
            "task_id": task["task_id"],
            "status": task["status"],
            "result": task.get("result"),
            "created_at": task["created_at"],
            "completed_at": task.get("completed_at")
        }
    
    def cleanup_old_tasks(self, max_age_hours: int = 24) -> int:
        """
        清理过期任务
        
        Args:
            max_age_hours: 最大保留时间（小时）
            
        Returns:
            清理的任务数量
        """
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        cleaned = 0
        
        task_ids_to_remove = []
        for task_id, task in self.tasks.items():
            created_at = datetime.fromisoformat(task["created_at"])
            if created_at < cutoff_time:
                task_ids_to_remove.append(task_id)
        
        for task_id in task_ids_to_remove:
            del self.tasks[task_id]
            cleaned += 1
        
        if cleaned > 0:
            self.logger.info(f"清理了 {cleaned} 个过期任务")
        
        return cleaned
    
    def get_all_tasks(self) -> Dict[str, Dict[str, Any]]:
        """
        获取所有任务（用于调试）
        
        Returns:
            所有任务的字典
        """
        return self.tasks.copy()


# 创建全局任务管理器实例
task_manager = TaskManager()

