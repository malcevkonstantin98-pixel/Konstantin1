from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from geoalchemy2.functions import ST_AsText, ST_Point
from typing import Optional, List

from app.models import Object, Defect, Task, User, DashboardStats


def get_objects(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    object_type: Optional[str] = None,
    status: Optional[str] = None,
    contractor_id: Optional[int] = None
) -> List[Object]:
    """Получение списка объектов с фильтрацией"""
    query = db.query(Object)
    
    if object_type:
        query = query.filter(Object.object_type == object_type)
    
    if status:
        query = query.filter(Object.status == status)
    
    if contractor_id:
        query = query.filter(Object.contractor_id == contractor_id)
    
    return query.offset(skip).limit(limit).all()


def get_object(db: Session, object_id: int) -> Optional[Object]:
    """Получение объекта по ID"""
    return db.query(Object).filter(Object.id == object_id).first()


def create_object(db: Session, obj_data) -> Object:
    """Создание нового объекта"""
    # Преобразование координат в формат PostGIS
    coordinates = ST_Point(obj_data.longitude, obj_data.latitude)
    
    db_object = Object(
        name=obj_data.name,
        address=obj_data.address,
        object_type=obj_data.object_type,
        status=obj_data.status,
        coordinates=coordinates,
        area_sqm=obj_data.area_sqm,
        contractor_id=obj_data.contractor_id,
        project_manager_id=obj_data.project_manager_id,
        start_date=obj_data.start_date.date() if obj_data.start_date else None,
        completion_date=obj_data.completion_date.date() if obj_data.completion_date else None,
        warranty_until=obj_data.warranty_until.date() if obj_data.warranty_until else None,
        budget=obj_data.budget,
        description=obj_data.description
    )
    
    db.add(db_object)
    db.commit()
    db.refresh(db_object)
    
    return db_object


def get_dashboard_stats(db: Session) -> dict:
    """Получение статистики для дашборда"""
    # Общее количество объектов
    total_objects = db.query(Object).count()
    
    # Объекты по статусам
    objects_by_status = db.query(
        Object.status,
        func.count(Object.id)
    ).group_by(Object.status).all()
    objects_by_status_dict = {status: count for status, count in objects_by_status}
    
    # Открытые дефекты
    open_defects = db.query(Defect).filter(
        Defect.status.in_(['open', 'in_progress'])
    ).count()
    
    # Задачи по приоритетам
    tasks_by_priority = db.query(
        Task.priority,
        func.count(Task.id)
    ).filter(Task.status != 'completed').group_by(Task.priority).all()
    tasks_by_priority_dict = {priority: count for priority, count in tasks_by_priority}
    
    # Истекающие гарантии (в течение 30 дней)
    thirty_days_from_now = datetime.utcnow() + timedelta(days=30)
    expiring_warranties = db.query(Object).filter(
        Object.warranty_until <= thirty_days_from_now,
        Object.warranty_until >= datetime.utcnow()
    ).count()
    
    # Просроченные задачи
    overdue_tasks = db.query(Task).filter(
        Task.due_date < datetime.utcnow().date(),
        Task.status != 'completed'
    ).count()
    
    return {
        "total_objects": total_objects,
        "objects_by_status": objects_by_status_dict,
        "open_defects": open_defects,
        "tasks_by_priority": tasks_by_priority_dict,
        "expiring_warranties": expiring_warranties,
        "overdue_tasks": overdue_tasks
    }


def get_object_coordinates(db: Session, object_id: int) -> Optional[tuple]:
    """Получение координат объекта"""
    obj = db.query(Object).filter(Object.id == object_id).first()
    if not obj:
        return None
    
    # Извлечение координат из Geography поля
    coord_text = db.query(ST_AsText(Object.coordinates)).filter(Object.id == object_id).scalar()
    if coord_text:
        # Формат: POINT(longitude latitude)
        parts = coord_text.replace('POINT(', '').replace(')', '').split()
        return float(parts[1]), float(parts[0])  # latitude, longitude
    
    return None
