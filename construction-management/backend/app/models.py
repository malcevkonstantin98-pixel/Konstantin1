from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, DECIMAL, DATE, TEXT, ForeignKey, ARRAY
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from geoalchemy2 import Geography
from datetime import datetime
import json

from app.config import settings

# Создание движка базы данных
engine = create_engine(settings.database_url)

# Сессия базы данных
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()


class User(Base):
    """Модель пользователя"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)
    phone = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    objects_as_contractor = relationship("Object", foreign_keys="Object.contractor_id", back_populates="contractor")
    objects_as_pm = relationship("Object", foreign_keys="Object.project_manager_id", back_populates="project_manager")
    reported_defects = relationship("Defect", foreign_keys="Defect.reported_by", back_populates="reporter")
    assigned_defects = relationship("Defect", foreign_keys="Defect.assigned_to", back_populates="assignee")
    assigned_tasks = relationship("Task", foreign_keys="Task.assigned_to", back_populates="assignee")
    created_tasks = relationship("Task", foreign_keys="Task.created_by", back_populates="creator")
    notifications = relationship("Notification", back_populates="user")


class Object(Base):
    """Модель объекта строительства"""
    __tablename__ = "objects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(String(500), nullable=False)
    object_type = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False)
    coordinates = Column(Geography('POINT', srid=4326), nullable=False)
    polygon = Column(Geography('POLYGON', srid=4326))
    area_sqm = Column(DECIMAL(10, 2))
    contractor_id = Column(Integer, ForeignKey("users.id"))
    project_manager_id = Column(Integer, ForeignKey("users.id"))
    start_date = Column(DATE)
    completion_date = Column(DATE)
    warranty_until = Column(DATE)
    budget = Column(DECIMAL(15, 2))
    description = Column(TEXT)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    contractor = relationship("User", foreign_keys=[contractor_id], back_populates="objects_as_contractor")
    project_manager = relationship("User", foreign_keys=[project_manager_id], back_populates="objects_as_pm")
    documents = relationship("Document", back_populates="object", cascade="all, delete-orphan")
    defects = relationship("Defect", back_populates="object", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="object", cascade="all, delete-orphan")
    field_reports = relationship("FieldReport", back_populates="object", cascade="all, delete-orphan")
    history = relationship("ObjectHistory", back_populates="object", cascade="all, delete-orphan")


class Document(Base):
    """Модель документа"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("objects.id"), nullable=False)
    name = Column(String(255), nullable=False)
    doc_type = Column(String(100), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    version = Column(Integer, default=1)
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    is_latest = Column(Boolean, default=True)
    
    # Связи
    object = relationship("Object", back_populates="documents")
    uploader = relationship("User")


class Defect(Base):
    """Модель дефекта"""
    __tablename__ = "defects"
    
    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("objects.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(TEXT)
    severity = Column(String(50), nullable=False)
    status = Column(String(50), nullable=False, default="open")
    location_description = Column(String(500))
    coordinates = Column(Geography('POINT', srid=4326))
    photo_paths = Column(ARRAY(String))
    reported_by = Column(Integer, ForeignKey("users.id"))
    assigned_to = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)
    due_date = Column(DATE)
    
    # Связи
    object = relationship("Object", back_populates="defects")
    reporter = relationship("User", foreign_keys=[reported_by], back_populates="reported_defects")
    assignee = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_defects")
    tasks = relationship("Task", back_populates="defect")


class Task(Base):
    """Модель задачи"""
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("objects.id"), nullable=False)
    defect_id = Column(Integer, ForeignKey("defects.id"))
    title = Column(String(255), nullable=False)
    description = Column(TEXT)
    task_type = Column(String(100), nullable=False)
    priority = Column(String(50), default="medium")
    status = Column(String(50), nullable=False, default="pending")
    assigned_to = Column(Integer, ForeignKey("users.id"))
    created_by = Column(Integer, ForeignKey("users.id"))
    due_date = Column(DATE)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    estimated_hours = Column(DECIMAL(8, 2))
    actual_hours = Column(DECIMAL(8, 2))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    object = relationship("Object", back_populates="tasks")
    defect = relationship("Defect", back_populates="tasks")
    assignee = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_tasks")
    creator = relationship("User", foreign_keys=[created_by], back_populates="created_tasks")
    field_reports = relationship("FieldReport", back_populates="task")


class FieldReport(Base):
    """Модель полевого отчёта"""
    __tablename__ = "field_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("objects.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.id"))
    report_date = Column(DATE, nullable=False)
    location = Column(Geography('POINT', srid=4326))
    weather_conditions = Column(String(255))
    description = Column(TEXT)
    media_paths = Column(ARRAY(String))
    voice_note_path = Column(String(500))
    qr_code_path = Column(String(500))
    author_id = Column(Integer, ForeignKey("users.id"))
    is_synced = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    synced_at = Column(DateTime)
    
    # Связи
    object = relationship("Object", back_populates="field_reports")
    task = relationship("Task", back_populates="field_reports")
    author = relationship("User")


class Notification(Base):
    """Модель уведомления"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(TEXT, nullable=False)
    notification_type = Column(String(50), nullable=False)
    is_read = Column(Boolean, default=False)
    related_object_id = Column(Integer, ForeignKey("objects.id"))
    related_task_id = Column(Integer, ForeignKey("tasks.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Связи
    user = relationship("User", back_populates="notifications")
    related_object = relationship("Object")
    related_task = relationship("Task")


class ObjectHistory(Base):
    """Модель истории изменений объекта"""
    __tablename__ = "object_history"
    
    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("objects.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(100), nullable=False)
    old_values = Column(String)  # JSON stored as string
    new_values = Column(String)  # JSON stored as string
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Связи
    object = relationship("Object", back_populates="history")
    user = relationship("User")
    
    def get_old_values(self):
        return json.loads(self.old_values) if self.old_values else {}
    
    def get_new_values(self):
        return json.loads(self.new_values) if self.new_values else {}


class Integration(Base):
    """Модель интеграции"""
    __tablename__ = "integrations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    config = Column(String)  # JSON stored as string
    is_active = Column(Boolean, default=True)
    last_sync = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_config(self):
        return json.loads(self.config) if self.config else {}
    
    def set_config(self, config_dict):
        self.config = json.dumps(config_dict)


# Функция для получения сессии базы данных
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Инициализация базы данных
def init_db():
    Base.metadata.create_all(bind=engine)
