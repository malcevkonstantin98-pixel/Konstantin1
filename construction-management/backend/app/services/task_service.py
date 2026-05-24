from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List

from app.models import Task


def get_tasks(
    db: Session,
    object_id: Optional[int] = None,
    status: Optional[str] = None,
    assigned_to: Optional[int] = None,
    skip: int = 0,
    limit: int = 100
) -> List[Task]:
    """Получение списка задач с фильтрацией"""
    query = db.query(Task)
    
    if object_id:
        query = query.filter(Task.object_id == object_id)
    
    if status:
        query = query.filter(Task.status == status)
    
    if assigned_to:
        query = query.filter(Task.assigned_to == assigned_to)
    
    return query.order_by(Task.due_date.asc()).offset(skip).limit(limit).all()


def get_task(db: Session, task_id: int) -> Optional[Task]:
    """Получение задачи по ID"""
    return db.query(Task).filter(Task.id == task_id).first()


def create_task(
    db: Session,
    title: str,
    object_id: int,
    task_type: str,
    description: Optional[str] = None,
    priority: str = "medium",
    assigned_to: Optional[int] = None,
    created_by: Optional[int] = None,
    due_date: Optional[datetime] = None,
    estimated_hours: Optional[float] = None,
    defect_id: Optional[int] = None
) -> Task:
    """Создание новой задачи"""
    db_task = Task(
        title=title,
        description=description,
        object_id=object_id,
        task_type=task_type,
        priority=priority,
        assigned_to=assigned_to,
        created_by=created_by,
        due_date=due_date.date() if due_date else None,
        estimated_hours=estimated_hours,
        defect_id=defect_id,
        status='pending'
    )
    
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    
    return db_task


def update_task_status(
    db: Session,
    task_id: int,
    status: str,
    actual_hours: Optional[float] = None
) -> Optional[Task]:
    """Обновление статуса задачи"""
    task = db.query(Task).filter(Task.id == task_id).first()
    
    if not task:
        return None
    
    task.status = status
    
    if status == 'in_progress' and not task.started_at:
        task.started_at = datetime.utcnow()
    
    if status == 'completed':
        task.completed_at = datetime.utcnow()
        if actual_hours:
            task.actual_hours = actual_hours
    
    db.commit()
    db.refresh(task)
    
    return task


def get_overdue_tasks(db: Session, user_id: Optional[int] = None) -> List[Task]:
    """Получение просроченных задач"""
    query = db.query(Task).filter(
        Task.due_date < datetime.utcnow().date(),
        Task.status != 'completed'
    )
    
    if user_id:
        query = query.filter(Task.assigned_to == user_id)
    
    return query.all()
