-- Включение расширения PostGIS для работы с геоданными
CREATE EXTENSION IF NOT EXISTS postgis;

-- Таблица пользователей с ролевой моделью
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('admin', 'project_manager', 'oks_engineer', 'operation_engineer', 'contractor', 'auditor')),
    phone VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица объектов строительства
CREATE TABLE objects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address VARCHAR(500) NOT NULL,
    object_type VARCHAR(100) NOT NULL CHECK (object_type IN ('residential', 'commercial', 'industrial', 'infrastructure', 'other')),
    status VARCHAR(50) NOT NULL CHECK (status IN ('construction', 'completed', 'warranty', 'operation', 'emergency')),
    coordinates GEOGRAPHY(POINT, 4326) NOT NULL,
    polygon GEOGRAPHY(POLYGON, 4326),
    area_sqm DECIMAL(10, 2),
    contractor_id INTEGER REFERENCES users(id),
    project_manager_id INTEGER REFERENCES users(id),
    start_date DATE,
    completion_date DATE,
    warranty_until DATE,
    budget DECIMAL(15, 2),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индекс для быстрого поиска объектов по местоположению
CREATE INDEX idx_objects_coordinates ON objects USING GIST (coordinates);

-- Таблица документов объекта
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    object_id INTEGER NOT NULL REFERENCES objects(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    doc_type VARCHAR(100) NOT NULL CHECK (doc_type IN ('project', 'executive_diagram', 'passport', 'work_log', 'act', 'other')),
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    mime_type VARCHAR(100),
    version INTEGER DEFAULT 1,
    uploaded_by INTEGER REFERENCES users(id),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_latest BOOLEAN DEFAULT TRUE
);

-- Таблица дефектов и замечаний
CREATE TABLE defects (
    id SERIAL PRIMARY KEY,
    object_id INTEGER NOT NULL REFERENCES objects(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    severity VARCHAR(50) NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    status VARCHAR(50) NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'resolved', 'closed')),
    location_description VARCHAR(500),
    coordinates GEOGRAPHY(POINT, 4326),
    photo_paths TEXT[],
    reported_by INTEGER REFERENCES users(id),
    assigned_to INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP,
    due_date DATE
);

-- Индекс для поиска дефектов по объекту
CREATE INDEX idx_defects_object_id ON defects(object_id);

-- Таблица задач и работ
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    object_id INTEGER NOT NULL REFERENCES objects(id) ON DELETE CASCADE,
    defect_id INTEGER REFERENCES defects(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    task_type VARCHAR(100) NOT NULL CHECK (task_type IN ('maintenance', 'repair', 'inspection', 'construction', 'other')),
    priority VARCHAR(50) DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    status VARCHAR(50) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'in_progress', 'review', 'completed', 'cancelled')),
    assigned_to INTEGER REFERENCES users(id),
    created_by INTEGER REFERENCES users(id),
    due_date DATE,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    estimated_hours DECIMAL(8, 2),
    actual_hours DECIMAL(8, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индекс для поиска задач по статусу и исполнителю
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_assigned_to ON tasks(assigned_to);

-- Таблица полевых отчётов
CREATE TABLE field_reports (
    id SERIAL PRIMARY KEY,
    object_id INTEGER NOT NULL REFERENCES objects(id) ON DELETE CASCADE,
    task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL,
    report_date DATE NOT NULL,
    location GEOGRAPHY(POINT, 4326),
    weather_conditions VARCHAR(255),
    description TEXT,
    media_paths TEXT[],
    voice_note_path VARCHAR(500),
    qr_code_path VARCHAR(500),
    author_id INTEGER REFERENCES users(id),
    is_synced BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    synced_at TIMESTAMP
);

-- Таблица уведомлений
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(50) NOT NULL CHECK (notification_type IN ('task_assigned', 'task_due', 'defect_reported', 'report_submitted', 'warranty_expiring', 'other')),
    is_read BOOLEAN DEFAULT FALSE,
    related_object_id INTEGER REFERENCES objects(id),
    related_task_id INTEGER REFERENCES tasks(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индекс для поиска непрочитанных уведомлений
CREATE INDEX idx_notifications_user_unread ON notifications(user_id, is_read);

-- Таблица истории изменений объектов
CREATE TABLE object_history (
    id SERIAL PRIMARY KEY,
    object_id INTEGER NOT NULL REFERENCES objects(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    old_values JSONB,
    new_values JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица интеграций (1С, Битрикс24)
CREATE TABLE integrations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL CHECK (name IN ('1c', 'bitrix24')),
    config JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_sync TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Создание тестовых пользователей
INSERT INTO users (email, password_hash, full_name, role, phone) VALUES
('admin@construction.ru', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7MebAJ.', 'Администратор Системы', 'admin', '+7 (495) 000-00-01'),
('pm@construction.ru', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7MebAJ.', 'Иванов Петр Сергеевич', 'project_manager', '+7 (495) 000-00-02'),
('oks@construction.ru', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7MebAJ.', 'Смирнов Алексей Владимирович', 'oks_engineer', '+7 (495) 000-00-03'),
('exploit@construction.ru', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7MebAJ.', 'Кузнецова Мария Игоревна', 'operation_engineer', '+7 (495) 000-00-04'),
('contractor@stroy.ru', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7MebAJ.', 'ООО "СтройМастер"', 'contractor', '+7 (495) 000-00-05'),
('audit@control.ru', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7MebAJ.', 'Петров Дмитрий Александрович', 'auditor', '+7 (495) 000-00-06');

-- Создание тестовых объектов Москвы и МО
INSERT INTO objects (name, address, object_type, status, coordinates, area_sqm, contractor_id, project_manager_id, start_date, completion_date, warranty_until, budget, description) VALUES
('ЖК "Северный"', 'г. Москва, ул. Академика Королёва, д. 15', 'residential', 'construction', 
 ST_GeogFromText('SRID=4326;POINT(37.6173 55.8237)'), 25000.00, 5, 2, '2023-01-15', '2024-12-30', NULL, 1500000000.00, 'Многоквартирный жилой комплекс, 3 корпуса, 25 этажей'),
 
('БЦ "Москва-Сити"', 'г. Москва, Пресненская наб., д. 12', 'commercial', 'completed', 
 ST_GeogFromText('SRID=4326;POINT(37.5370 55.7495)'), 45000.00, 5, 2, '2020-03-01', '2023-06-30', '2028-06-30', 3500000000.00, 'Деловой центр класса А, 3 этажа'),
 
('ТЦ "Подмосковье"', 'Московская обл., г. Химки, Ленинградский пр-т, д. 10', 'commercial', 'warranty', 
 ST_GeogFromText('SRID=4326;POINT(37.4307 55.8972)'), 18000.00, 5, 2, '2021-05-20', '2023-11-15', '2028-11-15', 980000000.00, 'Торговый центр с паркингом на 500 машиномест'),
 
('СК "Олимпийский"', 'г. Москва, проспект Мира, д. 56', 'infrastructure', 'operation', 
 ST_GeogFromText('SRID=4326;POINT(37.6261 55.7858)'), 32000.00, 5, 2, '2018-01-10', '2022-08-25', NULL, 5200000000.00, 'Спортивный комплекс с бассейном и ареной'),
 
('Инженерный корпус', 'Московская обл., г. Долгопрудный, Институтский пер., д. 9', 'industrial', 'emergency', 
 ST_GeogFromText('SRID=4326;POINT(37.5136 55.9378)'), 8500.00, 5, 2, '2015-06-01', '2017-03-20', NULL, 450000000.00, 'Производственно-складской комплекс, требует ремонта');

-- Создание тестовых дефектов
INSERT INTO defects (object_id, title, description, severity, status, location_description, coordinates, reported_by, assigned_to, due_date) VALUES
(1, 'Трещины в фундаменте корпуса 2', 'Обнаружены вертикальные трещины шириной до 2мм', 'high', 'open', 'Корпус 2, секция А, фундамент', 
 ST_GeogFromText('SRID=4326;POINT(37.6175 55.8239)'), 3, 5, '2024-02-15'),
 
(3, 'Протечка кровли', 'Протечка в зоне ресторана на 3 этаже', 'medium', 'in_progress', '3 этаж, техническое помещение', 
 NULL, 4, 5, '2024-02-10'),
 
(5, 'Аварийное состояние электрощитовой', 'Требуется замена оборудования', 'critical', 'open', 'Главный распределительный щит', 
 NULL, 4, 5, '2024-02-05');

-- Создание тестовых задач
INSERT INTO tasks (object_id, defect_id, title, description, task_type, priority, status, assigned_to, created_by, due_date, estimated_hours) VALUES
(1, 1, 'Усиление фундамента', 'Выполнить инъектирование трещин и установку усиливающих элементов', 'repair', 'urgent', 'pending', 5, 3, '2024-02-15', 120.00),
(3, 2, 'Ремонт кровли', 'Замена гидроизоляционного покрытия', 'repair', 'high', 'in_progress', 5, 4, '2024-02-10', 40.00),
(5, 3, 'Замена электрощитового оборудования', 'Полная замена ГРЩ на современное оборудование', 'repair', 'urgent', 'pending', 5, 4, '2024-02-05', 80.00),
(2, NULL, 'Плановое ТО системы вентиляции', 'Ежеквартальное обслуживание', 'maintenance', 'medium', 'pending', 5, 4, '2024-02-20', 16.00),
(4, NULL, 'Инспекция спортивных покрытий', 'Проверка состояния покрытий арен', 'inspection', 'low', 'pending', 5, 3, '2024-03-01', 8.00);

-- Создание тестовых уведомлений
INSERT INTO notifications (user_id, title, message, notification_type, related_object_id, related_task_id) VALUES
(5, 'Новая задача назначена', 'Вам назначена задача: Усиление фундамента', 'task_assigned', 1, 1),
(2, 'Истекает гарантия', 'Гарантия на объект ТЦ "Подмосковье" истекает через 30 дней', 'warranty_expiring', 3, NULL),
(4, 'Зарегистрирован дефект', 'Зарегистрирован новый дефект: Аварийное состояние электрощитовой', 'defect_reported', 5, NULL);

COMMENT ON TABLE users IS 'Пользователи системы с ролевой моделью';
COMMENT ON TABLE objects IS 'Объекты строительства и эксплуатации';
COMMENT ON TABLE defects IS 'Дефекты и замечания по объектам';
COMMENT ON TABLE tasks IS 'Задачи и работы';
COMMENT ON TABLE field_reports IS 'Полевые отчёты инспекторов';
COMMENT ON TABLE notifications IS 'Уведомления пользователей';
