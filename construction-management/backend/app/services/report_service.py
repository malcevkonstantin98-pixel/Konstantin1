from sqlalchemy.orm import Session
from datetime import datetime, date
from geoalchemy2.functions import ST_Point
from typing import Optional, List

from app.models import FieldReport


def get_field_reports(
    db: Session,
    object_id: Optional[int] = None,
    task_id: Optional[int] = None,
    author_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100
) -> List[FieldReport]:
    """Получение списка полевых отчётов"""
    query = db.query(FieldReport)
    
    if object_id:
        query = query.filter(FieldReport.object_id == object_id)
    
    if task_id:
        query = query.filter(FieldReport.task_id == task_id)
    
    if author_id:
        query = query.filter(FieldReport.author_id == author_id)
    
    return query.order_by(FieldReport.report_date.desc()).offset(skip).limit(limit).all()


def create_field_report(
    db: Session,
    object_id: int,
    description: str,
    task_id: Optional[int] = None,
    weather_conditions: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    author_id: Optional[int] = None,
    media_paths: Optional[List[str]] = None
) -> FieldReport:
    """Создание полевого отчёта"""
    location = None
    if latitude and longitude:
        location = ST_Point(longitude, latitude)
    
    db_report = FieldReport(
        object_id=object_id,
        task_id=task_id,
        report_date=date.today(),
        location=location,
        weather_conditions=weather_conditions,
        description=description,
        media_paths=media_paths or [],
        author_id=author_id,
        is_synced=True
    )
    
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    
    return db_report


def save_offline_report(
    db: Session,
    object_id: int,
    description: str,
    task_id: Optional[int] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    author_id: Optional[int] = None
) -> FieldReport:
    """Сохранение офлайн-отчёта для последующей синхронизации"""
    location = None
    if latitude and longitude:
        location = ST_Point(longitude, latitude)
    
    db_report = FieldReport(
        object_id=object_id,
        task_id=task_id,
        report_date=date.today(),
        location=location,
        description=description,
        author_id=author_id,
        is_synced=False
    )
    
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    
    return db_report


def sync_offline_reports(db: Session) -> int:
    """Синхронизация офлайн-отчётов"""
    unsynced_reports = db.query(FieldReport).filter(
        FieldReport.is_synced == False
    ).all()
    
    for report in unsynced_reports:
        report.is_synced = True
        report.synced_at = datetime.utcnow()
    
    db.commit()
    
    return len(unsynced_reports)
