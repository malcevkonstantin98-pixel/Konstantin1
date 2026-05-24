import React, { useState, useEffect } from 'react'

const MapView = () => {
  const [selectedStatus, setSelectedStatus] = useState('all')
  const [selectedType, setSelectedType] = useState('all')
  
  const objects = [
    { id: 1, name: 'ЖК "Северный"', address: 'г. Москва, ул. Академика Королёва, д. 15', status: 'construction', lat: 55.8237, lng: 37.6173 },
    { id: 2, name: 'БЦ "Москва-Сити"', address: 'г. Москва, Пресненская наб., д. 12', status: 'completed', lat: 55.7495, lng: 37.5370 },
    { id: 3, name: 'ТЦ "Подмосковье"', address: 'Московская обл., г. Химки, Ленинградский пр-т, д. 10', status: 'warranty', lat: 55.8972, lng: 37.4307 },
    { id: 4, name: 'СК "Олимпийский"', address: 'г. Москва, проспект Мира, д. 56', status: 'operation', lat: 55.7858, lng: 37.6261 },
    { id: 5, name: 'Инженерный корпус', address: 'Московская обл., г. Долгопрудный, Институтский пер., д. 9', status: 'emergency', lat: 55.9378, lng: 37.5136 }
  ]

  const statusColors = {
    construction: '#dbeafe',
    completed: '#dcfce7',
    warranty: '#fef3c7',
    operation: '#e0e7ff',
    emergency: '#fee2e2'
  }

  const statusBorderColors = {
    construction: '#1e40af',
    completed: '#166534',
    warranty: '#92400e',
    operation: '#3730a3',
    emergency: '#991b1b'
  }

  const statusLabels = {
    construction: 'Строится',
    completed: 'Сдан',
    warranty: 'На гарантии',
    operation: 'Эксплуатация',
    emergency: 'Аварийный'
  }

  const filteredObjects = objects.filter(obj => {
    if (selectedStatus !== 'all' && obj.status !== selectedStatus) return false
    if (selectedType !== 'all') return true
    return true
  })

  return (
    <div>
      <h2 style={{ marginBottom: '1.5rem' }}>🗺️ Карта объектов</h2>
      
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', marginBottom: '1rem' }}>
          <select 
            value={selectedStatus} 
            onChange={(e) => setSelectedStatus(e.target.value)}
            style={{ padding: '0.5rem', borderRadius: '0.375rem', border: '1px solid var(--border-color)' }}
          >
            <option value="all">Все статусы</option>
            <option value="construction">Строится</option>
            <option value="completed">Сдан</option>
            <option value="warranty">На гарантии</option>
            <option value="operation">Эксплуатация</option>
            <option value="emergency">Аварийный</option>
          </select>
          
          <button className="btn btn-primary">Применить фильтры</button>
        </div>

        <div style={{ 
          height: '500px', 
          backgroundColor: '#e5e7eb', 
          borderRadius: '0.5rem',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          flexDirection: 'column',
          gap: '1rem'
        }}>
          <div style={{ fontSize: '3rem' }}>🗺️</div>
          <p style={{ color: 'var(--text-secondary)', textAlign: 'center' }}>
            Для работы карты требуется API ключ Яндекс.Карт<br/>
            Зарегистрируйте ключ в кабинете разработчика Яндекс и добавьте его в .env файл
          </p>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
            Отображено объектов: {filteredObjects.length}
          </p>
        </div>
      </div>

      <div className="card">
        <h3 className="card-title">Список объектов</h3>
        <div style={{ display: 'grid', gap: '1rem' }}>
          {filteredObjects.map(obj => (
            <div key={obj.id} style={{ 
              display: 'flex', 
              justifyContent: 'space-between', 
              alignItems: 'center',
              padding: '1rem',
              border: '1px solid var(--border-color)',
              borderRadius: '0.5rem',
              backgroundColor: statusColors[obj.status]
            }}>
              <div>
                <h4 style={{ fontWeight: '600', marginBottom: '0.25rem' }}>{obj.name}</h4>
                <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>{obj.address}</p>
              </div>
              <span className={`status-badge status-${obj.status}`}>
                {statusLabels[obj.status]}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default MapView
