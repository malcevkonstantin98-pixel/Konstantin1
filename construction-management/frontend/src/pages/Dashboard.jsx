import React, { useState, useEffect } from 'react'

const Dashboard = () => {
  const [stats, setStats] = useState({
    total_objects: 5,
    objects_by_status: {
      construction: 1,
      completed: 1,
      warranty: 1,
      operation: 1,
      emergency: 1
    },
    open_defects: 3,
    tasks_by_priority: {
      low: 1,
      medium: 2,
      high: 1,
      urgent: 1
    },
    expiring_warranties: 1,
    overdue_tasks: 2
  })

  const statusColors = {
    construction: 'status-construction',
    completed: 'status-completed',
    warranty: 'status-warranty',
    operation: 'status-operation',
    emergency: 'status-emergency'
  }

  const statusLabels = {
    construction: 'Строится',
    completed: 'Сдан',
    warranty: 'На гарантии',
    operation: 'Эксплуатация',
    emergency: 'Аварийный'
  }

  return (
    <div>
      <h2 style={{ marginBottom: '1.5rem' }}>Панель мониторинга</h2>
      
      <div style={{ 
        display: 'grid', 
        gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', 
        gap: '1.5rem',
        marginBottom: '2rem'
      }}>
        <div className="card">
          <h3 className="card-title">📊 Объекты</h3>
          <p style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--primary-color)' }}>
            {stats.total_objects}
          </p>
          <p style={{ color: 'var(--text-secondary)' }}>Всего объектов</p>
        </div>

        <div className="card">
          <h3 className="card-title">⚠️ Дефекты</h3>
          <p style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--danger-color)' }}>
            {stats.open_defects}
          </p>
          <p style={{ color: 'var(--text-secondary)' }}>Открытых замечаний</p>
        </div>

        <div className="card">
          <h3 className="card-title">📋 Задачи</h3>
          <p style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--warning-color)' }}>
            {stats.overdue_tasks}
          </p>
          <p style={{ color: 'var(--text-secondary)' }}>Просрочено</p>
        </div>

        <div className="card">
          <h3 className="card-title">⏰ Гарантии</h3>
          <p style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--success-color)' }}>
            {stats.expiring_warranties}
          </p>
          <p style={{ color: 'var(--text-secondary)' }}>Истекают скоро</p>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem' }}>
        <div className="card">
          <h3 className="card-title">Статусы объектов</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {Object.entries(stats.objects_by_status).map(([status, count]) => (
              <div key={status} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span className={`status-badge ${statusColors[status]}`}>
                  {statusLabels[status]}
                </span>
                <span style={{ fontWeight: '600' }}>{count}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h3 className="card-title">Приоритеты задач</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {Object.entries(stats.tasks_by_priority).map(([priority, count]) => (
              <div key={priority} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ textTransform: 'capitalize' }}>
                  {priority === 'urgent' && '🔴 '}
                  {priority === 'high' && '🟠 '}
                  {priority === 'medium' && '🟡 '}
                  {priority === 'low' && '🟢 '}
                  {priority === 'urgent' ? 'Срочная' : 
                   priority === 'high' ? 'Высокий' :
                   priority === 'medium' ? 'Средний' : 'Низкий'}
                </span>
                <span style={{ fontWeight: '600' }}>{count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card" style={{ marginTop: '1.5rem' }}>
        <h3 className="card-title">🗺️ Быстрый доступ к карте</h3>
        <p style={{ marginBottom: '1rem', color: 'var(--text-secondary)' }}>
          Просматривайте все объекты на интерактивной карте Яндекс с фильтрацией по статусам и типам
        </p>
        <a href="/map" className="btn btn-primary">
          Открыть карту
        </a>
      </div>
    </div>
  )
}

export default Dashboard
