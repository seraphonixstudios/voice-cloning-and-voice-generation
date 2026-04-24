import logging
import uuid
from pathlib import Path
from typing import Optional, List, Callable, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from PyQt6.QtCore import QObject, pyqtSignal, QThread

logger = logging.getLogger('VoxForge.Batch')


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class BatchTask:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    text: str = ""
    voice_id: str = ""
    output_path: Optional[Path] = None
    status: TaskStatus = TaskStatus.PENDING
    progress: float = 0.0
    error_message: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Voice parameters
    pitch: float = 0.0
    speed: float = 1.0
    volume: float = 0.0
    
    # Effects settings
    apply_eq: bool = False
    apply_compressor: bool = False
    apply_reverb: bool = False
    
    # Callback for completion
    on_complete: Optional[Callable] = None


class BatchProcessor(QObject):
    task_started = pyqtSignal(str)
    task_progress = pyqtSignal(str, float)
    task_completed = pyqtSignal(str, bool)
    task_failed = pyqtSignal(str, str)
    queue_updated = pyqtSignal(int)
    all_completed = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self._queue: List[BatchTask] = []
        self._completed: List[BatchTask] = []
        self._failed: List[BatchTask] = []
        self._current_task: Optional[BatchTask] = None
        self._is_running: bool = False
        self._should_stop: bool = False
        self._worker_thread: Optional[QThread] = None
        
        # Settings
        self._max_retries: int = 3
        self._retry_delay: float = 1.0
        self._parallel_processing: bool = False
        self._max_parallel: int = 2
        
    def add_task(self, task: BatchTask) -> str:
        self._queue.append(task)
        self.queue_updated.emit(len(self._queue))
        logger.info(f'Added task {task.id} to queue')
        return task.id
    
    def add_tasks(self, tasks: List[BatchTask]) -> List[str]:
        ids = []
        for task in tasks:
            self._queue.append(task)
            ids.append(task.id)
        self.queue_updated.emit(len(self._queue))
        logger.info(f'Added {len(tasks)} tasks to queue')
        return ids
    
    def remove_task(self, task_id: str) -> bool:
        for i, task in enumerate(self._queue):
            if task.id == task_id and task.status == TaskStatus.PENDING:
                self._queue.pop(i)
                self.queue_updated.emit(len(self._queue))
                return True
        return False
    
    def start_processing(self):
        if self._is_running:
            logger.warning('Batch processor already running')
            return
            
        if not self._queue:
            logger.info('No tasks in queue')
            return
            
        self._is_running = True
        self._should_stop = False
        
        self._worker_thread = QThread()
        self._worker_thread.run = self._process_queue
        self._worker_thread.start()
        
        logger.info('Batch processing started')
    
    def stop_processing(self):
        self._should_stop = True
        logger.info('Batch processing stop requested')
    
    def pause_processing(self):
        # Implementation for pause
        pass
    
    def _process_queue(self):
        while self._queue and not self._should_stop:
            self._current_task = self._queue.pop(0)
            self.queue_updated.emit(len(self._queue))
            
            self._process_task(self._current_task)
            
            if self._current_task.status == TaskStatus.COMPLETED:
                self._completed.append(self._current_task)
            elif self._current_task.status == TaskStatus.FAILED:
                self._failed.append(self._current_task)
        
        self._is_running = False
        self._current_task = None
        
        if not self._should_stop:
            self.all_completed.emit()
            logger.info('Batch processing completed')
    
    def _process_task(self, task: BatchTask):
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        self.task_started.emit(task.id)
        
        try:
            # Simulate processing
            for i in range(10):
                if self._should_stop:
                    task.status = TaskStatus.CANCELLED
                    return
                    
                task.progress = (i + 1) * 10
                self.task_progress.emit(task.id, task.progress)
                
                # Simulate work
                import time
                time.sleep(0.5)
            
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            task.progress = 100.0
            
            self.task_completed.emit(task.id, True)
            
            if task.on_complete:
                task.on_complete(task)
                
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.completed_at = datetime.now()
            
            self.task_failed.emit(task.id, str(e))
            logger.error(f'Task {task.id} failed: {e}')
    
    def get_queue(self) -> List[BatchTask]:
        return self._queue.copy()
    
    def get_completed(self) -> List[BatchTask]:
        return self._completed.copy()
    
    def get_failed(self) -> List[BatchTask]:
        return self._failed.copy()
    
    def get_current_task(self) -> Optional[BatchTask]:
        return self._current_task
    
    def is_running(self) -> bool:
        return self._is_running
    
    def clear_completed(self):
        self._completed.clear()
        logger.info('Cleared completed tasks')
    
    def clear_failed(self):
        self._failed.clear()
        logger.info('Cleared failed tasks')
    
    def retry_failed(self):
        for task in self._failed.copy():
            task.status = TaskStatus.PENDING
            task.progress = 0.0
            task.error_message = None
            self._queue.append(task)
        
        self._failed.clear()
        self.queue_updated.emit(len(self._queue))
        logger.info(f'Requeued {len(self._queue)} failed tasks')
    
    def export_report(self, path: Path):
        import json
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'completed': [
                {
                    'id': t.id,
                    'text': t.text[:50] + '...' if len(t.text) > 50 else t.text,
                    'voice': t.voice_id,
                    'output': str(t.output_path) if t.output_path else None,
                    'duration': (t.completed_at - t.started_at).total_seconds() if t.completed_at and t.started_at else 0
                }
                for t in self._completed
            ],
            'failed': [
                {
                    'id': t.id,
                    'text': t.text[:50] + '...' if len(t.text) > 50 else t.text,
                    'error': t.error_message
                }
                for t in self._failed
            ],
            'stats': {
                'total_completed': len(self._completed),
                'total_failed': len(self._failed),
                'success_rate': len(self._completed) / (len(self._completed) + len(self._failed)) * 100 if (self._completed or self._failed) else 0
            }
        }
        
        with open(path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f'Batch report exported to {path}')
    
    def reorder_tasks(self, task_ids: List[str]):
        new_queue = []
        id_map = {t.id: t for t in self._queue}
        
        for task_id in task_ids:
            if task_id in id_map:
                new_queue.append(id_map[task_id])
        
        self._queue = new_queue
        self.queue_updated.emit(len(self._queue))


batch_processor = BatchProcessor()
