from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List

from app.models import Defect


def get_defects(
    db: Session,
    object_id: Optional[int] = None,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    skip: int = 0,
    limit: int = 100
) -> List[Defect]:
    """Получение списка дефектов с фильтрацией"""
    query = db.query(Defect)
    
    if object_id:
        query = query.filter(Defect.object_id == object_id)
    
    if status:
        query = query.filter(Defect.status == status)
    
    if severity:
        query = query.filter(Defect.severity == severity)
    
    return query.order_by(Defect.created_at.desc()).offset(skip).limit(limit).all()


def get_defect(db: Session, defect_id: int) -> Optional[Defect]:
    """Получение дефекта по ID"""
    return db.query(Defect).filter(Defect.id == defect_id).first()


def create_defect(
    db: Session,
    title: str,
    description: Optional[str],
    object_id: int,
    severity: str,
    reported_by: int
) -> Defect:
    """Создание нового дефекта"""
    db_defect = Defect(
        title=title,
        description=description,
        object_id=object_id,
        severity=severity,
        reported_by=reported_by,
        status='open'
    )
    
    db.add(db_defect)
    db.commit()
    db.refresh(db_defect)
    
    return db_defect


def update_defect_status(
    db: Session,
    defect_id: int,
    status: str,
    assigned_to: Optional[int] = None
) -> Optional[Defect]:
    """Обновление статуса дефекта"""
    defect = db.query(Defect).filter(Defect.id == defect_id).first()
    
    if not defect:
        return None
    
    defect.status = status
    
    if assigned_to:
        defect.assigned_to = assigned_to
    
    if status == 'resolved':
        defect.resolved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(defect)
    
    return defect
