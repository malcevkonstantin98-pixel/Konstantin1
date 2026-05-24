import React from 'react'

const ObjectsList = () => {
  const objects = [
    { id: 1, name: 'ЖК "Северный"', address: 'г. Москва, ул. Академика Королёва, д. 15', status: 'construction', type: 'residential', area: 25000 },
    { id: 2, name: 'БЦ "Москва-Сити"', address: 'г. Москва, Пресненская наб., д. 12', status: 'completed', type: 'commercial', area: 45000 },
    { id: 3, name: 'ТЦ "Подмосковье"', address: 'Московская обл., г. Химки, Ленинградский пр-т, д. 10', status: 'warranty', type: 'commercial', area: 18000 },
    { id: 4, name: 'СК "Олимпийский"', address: 'г. Москва, проспект Мира, д. 56', status: 'operation', type: 'infrastructure', area: 32000 },
    { id: 5, name: 'Инженерный корпус', address: 'Московская обл., г. Долгопрудный, Институтский пер., д. 9', status: 'emergency', type: 'industrial', area: 8500 }
  ]

  const statusLabels = {
    construction: 'Строится',
    completed: 'Сдан',
    warranty: 'На гарантии',
    operation: 'Эксплуатация',
    emergency: 'Аварийный'
  }

  const typeLabels = {
    residential: 'Жилой',
    commercial: 'Коммерческий',
    industrial: 'Промышленный',
    infrastructure: 'Инфраструктура',
    other: 'Другое'
  }

  return (
    <div>
      <h2 style={{ marginBottom: '1.5rem' }}>📋 Объекты</h2>
      
      <div className="card">
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '2px solid var(--border-color)', textAlign: 'left' }}>
              <th style={{ padding: '0.75rem' }}>Название</th>
              <th style={{ padding: '0.75rem' }}>Адрес</th>
              <th style={{ padding: '0.75rem' }}>Тип</th>
              <th style={{ padding: '0.75rem' }}>Статус</th>
              <th style={{ padding: '0.75rem' }}>Площадь</th>
              <th style={{ padding: '0.75rem' }}>Действия</th>
            </tr>
          </thead>
          <tbody>
            {objects.map(obj => (
              <tr key={obj.id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                <td style={{ padding: '0.75rem', fontWeight: '500' }}>{obj.name}</td>
                <td style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>{obj.address}</td>
                <td style={{ padding: '0.75rem' }}>{typeLabels[obj.type]}</td>
                <td style={{ padding: '0.75rem' }}>
                  <span className={`status-badge status-${obj.status}`}>
                    {statusLabels[obj.status]}
                  </span>
                </td>
                <td style={{ padding: '0.75rem' }}>{obj.area.toLocaleString()} м²</td>
                <td style={{ padding: '0.75rem' }}>
                  <button className="btn btn-primary" style={{ padding: '0.375rem 0.75rem', fontSize: '0.875rem' }}>
                    Подробнее
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default ObjectsList
