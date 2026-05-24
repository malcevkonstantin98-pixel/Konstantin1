from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr
from typing import Optional, List

from app.config import settings
from app.models import get_db, User, Object, Defect, Task, Notification, FieldReport
from app.services import object_service, task_service, defect_service, report_service

# Настройка безопасности
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Создание приложения FastAPI
app = FastAPI(
    title="Система управления капитальным строительством",
    description="Единое веб-приложение для специалистов ОКС и службы эксплуатации",
    version="1.0.0"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Модели Pydantic для запросов/ответов
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[str] = None


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: str
    phone: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    phone: Optional[str]
    is_active: bool
    
    class Config:
        from_attributes = True


class ObjectCreate(BaseModel):
    name: str
    address: str
    object_type: str
    status: str
    latitude: float
    longitude: float
    area_sqm: Optional[float] = None
    contractor_id: Optional[int] = None
    project_manager_id: Optional[int] = None
    start_date: Optional[datetime] = None
    completion_date: Optional[datetime] = None
    warranty_until: Optional[datetime] = None
    budget: Optional[float] = None
    description: Optional[str] = None


class ObjectResponse(BaseModel):
    id: int
    name: str
    address: str
    object_type: str
    status: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    area_sqm: Optional[float] = None
    contractor_id: Optional[int] = None
    project_manager_id: Optional[int] = None
    start_date: Optional[datetime] = None
    completion_date: Optional[datetime] = None
    warranty_until: Optional[datetime] = None
    budget: Optional[float] = None
    description: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_objects: int
    objects_by_status: dict
    open_defects: int
    tasks_by_priority: dict
    expiring_warranties: int
    overdue_tasks: int


# Утилиты аутентификации
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Неверные учетные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token = credentials.credentials
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        email: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        role: str = payload.get("role")
        
        if email is None or user_id is None:
            raise credentials_exception
            
        token_data = TokenData(email=email, user_id=user_id, role=role)
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == token_data.email).first()
    if user is None or not user.is_active:
        raise credentials_exception
    
    return user


# Эндпоинты аутентификации
@app.post("/api/v1/auth/login", response_model=Token)
async def login(
    email: EmailStr,
    password: str,
    db: Session = Depends(get_db)
):
    """Аутентификация пользователя"""
    user = db.query(User).filter(User.email == email).first()
    
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Пользователь деактивирован"
        )
    
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": user.role},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/v1/auth/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Получение информации о текущем пользователе"""
    return current_user


# Эндпоинты объектов
@app.get("/api/v1/objects", response_model=List[ObjectResponse])
async def get_objects(
    skip: int = 0,
    limit: int = 100,
    object_type: Optional[str] = None,
    status: Optional[str] = None,
    contractor_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение списка объектов с фильтрацией"""
    return object_service.get_objects(
        db, skip=skip, limit=limit,
        object_type=object_type, status=status,
        contractor_id=contractor_id
    )


@app.get("/api/v1/objects/{object_id}", response_model=ObjectResponse)
async def get_object(
    object_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение объекта по ID"""
    obj = object_service.get_object(db, object_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return obj


@app.post("/api/v1/objects", response_model=ObjectResponse)
async def create_object(
    obj_data: ObjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Создание нового объекта"""
    # Проверка прав доступа
    if current_user.role not in ['admin', 'project_manager']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для создания объекта"
        )
    
    return object_service.create_object(db, obj_data)


@app.get("/api/v1/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение статистики для дашборда"""
    stats = object_service.get_dashboard_stats(db)
    return stats


# Эндпоинты дефектов
@app.get("/api/v1/defects")
async def get_defects(
    object_id: Optional[int] = None,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение списка дефектов"""
    return defect_service.get_defects(
        db, object_id=object_id, status=status,
        severity=severity, skip=skip, limit=limit
    )


@app.post("/api/v1/defects")
async def create_defect(
    title: str,
    description: Optional[str] = None,
    object_id: int = None,
    severity: str = "medium",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Создание нового дефекта"""
    return defect_service.create_defect(
        db, title=title, description=description,
        object_id=object_id, severity=severity,
        reported_by=current_user.id
    )


# Эндпоинты задач
@app.get("/api/v1/tasks")
async def get_tasks(
    object_id: Optional[int] = None,
    status: Optional[str] = None,
    assigned_to: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение списка задач"""
    return task_service.get_tasks(
        db, object_id=object_id, status=status,
        assigned_to=assigned_to, skip=skip, limit=limit
    )


# Эндпоинты полевых отчётов
@app.post("/api/v1/reports")
async def create_field_report(
    object_id: int,
    description: str,
    task_id: Optional[int] = None,
    weather_conditions: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Создание полевого отчёта"""
    return report_service.create_field_report(
        db, object_id=object_id, task_id=task_id,
        description=description, weather_conditions=weather_conditions,
        latitude=latitude, longitude=longitude,
        author_id=current_user.id
    )


# Эндпоинты уведомлений
@app.get("/api/v1/notifications")
async def get_notifications(
    unread_only: bool = False,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение уведомлений пользователя"""
    query = db.query(Notification).filter(Notification.user_id == current_user.id)
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    notifications = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()
    return notifications


@app.put("/api/v1/notifications/{notification_id}/read")
async def mark_notification_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Отметка уведомления как прочитанного"""
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user.id
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Уведомление не найдено")
    
    notification.is_read = True
    db.commit()
    
    return {"message": "Уведомление отмечено как прочитанное"}


# Интеграционные эндпоинты (для 1С и Битрикс24)
@app.get("/api/v1/integration/1c/objects")
async def integration_1c_objects(
    db: Session = Depends(get_db)
):
    """Экспорт объектов для 1С"""
    # Здесь будет логика экспорта данных в формат 1С
    objects = db.query(Object).all()
    return {
        "objects": [
            {
                "id": obj.id,
                "name": obj.name,
                "address": obj.address,
                "status": obj.status,
                "budget": float(obj.budget) if obj.budget else None
            }
            for obj in objects
        ]
    }


@app.post("/api/v1/integration/bitrix24/webhook")
async def bitrix24_webhook(
    webhook_data: dict,
    db: Session = Depends(get_db)
):
    """Вебхук для интеграции с Битрикс24"""
    # Здесь будет логика обработки вебхуков из Битрикс24
    # Например, создание задач из сделок или контактов
    
    return {"status": "received", "data": webhook_data}


# Health check
@app.get("/health")
async def health_check():
    """Проверка работоспособности API"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


# Корневой эндпоинт
@app.get("/")
async def root():
    """Информация об API"""
    return {
        "name": "Система управления капитальным строительством",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }
