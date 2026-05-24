import React from 'react'

const TasksPage = () => {
  const tasks = [
    { id: 1, title: 'Усиление фундамента', object: 'ЖК "Северный"', priority: 'urgent', status: 'pending', dueDate: '2024-02-15' },
    { id: 2, title: 'Ремонт кровли', object: 'ТЦ "Подмосковье"', priority: 'high', status: 'in_progress', dueDate: '2024-02-10' },
    { id: 3, title: 'Замена электрощитового оборудования', object: 'Инженерный корпус', priority: 'urgent', status: 'pending', dueDate: '2024-02-05' },
    { id: 4, title: 'Плановое ТО системы вентиляции', object: 'БЦ "Москва-Сити"', priority: 'medium', status: 'pending', dueDate: '2024-02-20' },
    { id: 5, title: 'Инспекция спортивных покрытий', object: 'СК "Олимпийский"', priority: 'low', status: 'pending', dueDate: '2024-03-01' }
  ]

  const priorityLabels = {
    urgent: { text: 'Срочная', color: '#ef4444' },
    high: { text: 'Высокий', color: '#f97316' },
    medium: { text: 'Средний', color: '#eab308' },
    low: { text: 'Низкий', color: '#22c55e' }
  }

  const statusLabels = {
    pending: 'Ожидает',
    in_progress: 'В работе',
    review: 'На проверке',
    completed: 'Завершено',
    cancelled: 'Отменено'
  }

  return (
    <div>
      <h2 style={{ marginBottom: '1.5rem' }}>📋 Задачи</h2>
      
      <div className="card">
        <div style={{ display: 'grid', gap: '1rem' }}>
          {tasks.map(task => (
            <div key={task.id} style={{ 
              display: 'flex', 
              justifyContent: 'space-between', 
              alignItems: 'center',
              padding: '1rem',
              border: '1px solid var(--border-color)',
              borderRadius: '0.5rem'
            }}>
              <div style={{ flex: 1 }}>
                <h4 style={{ fontWeight: '600', marginBottom: '0.25rem' }}>{task.title}</h4>
                <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                  Объект: {task.object}
                </p>
              </div>
              
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                <span style={{ 
                  padding: '0.25rem 0.75rem', 
                  borderRadius: '9999px', 
                  fontSize: '0.75rem',
                  fontWeight: '500',
                  backgroundColor: priorityLabels[task.priority].color + '20',
                  color: priorityLabels[task.priority].color
                }}>
                  {priorityLabels[task.priority].text}
                </span>
                
                <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                  {statusLabels[task.status]}
                </span>
                
                <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                  до {new Date(task.dueDate).toLocaleDateString('ru-RU')}
                </span>
                
                <button className="btn btn-primary" style={{ padding: '0.375rem 0.75rem', fontSize: '0.875rem' }}>
                  Детали
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default TasksPage
