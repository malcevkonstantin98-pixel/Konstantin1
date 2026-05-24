import React, { useState } from 'react'

const FieldReport = () => {
  const [formData, setFormData] = useState({
    objectId: '',
    description: '',
    weatherConditions: '',
    latitude: '',
    longitude: ''
  })

  const objects = [
    { id: 1, name: 'ЖК "Северный"' },
    { id: 2, name: 'БЦ "Москва-Сити"' },
    { id: 3, name: 'ТЦ "Подмосковье"' },
    { id: 4, name: 'СК "Олимпийский"' },
    { id: 5, name: 'Инженерный корпус' }
  ]

  const handleSubmit = (e) => {
    e.preventDefault()
    alert('Отчёт сохранён! (демо-режим)')
    console.log('Form data:', formData)
  }

  const handleGetLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setFormData({
            ...formData,
            latitude: position.coords.latitude.toFixed(6),
            longitude: position.coords.longitude.toFixed(6)
          })
        },
        (error) => {
          alert('Не удалось получить местоположение: ' + error.message)
        }
      )
    } else {
      alert('Геолокация не поддерживается вашим браузером')
    }
  }

  return (
    <div>
      <h2 style={{ marginBottom: '1.5rem' }}>📝 Полевой отчёт</h2>
      
      <div className="card">
        <form onSubmit={handleSubmit}>
          <div style={{ display: 'grid', gap: '1.5rem' }}>
            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                Объект *
              </label>
              <select
                value={formData.objectId}
                onChange={(e) => setFormData({ ...formData, objectId: e.target.value })}
                required
                style={{ 
                  width: '100%', 
                  padding: '0.75rem', 
                  borderRadius: '0.375rem', 
                  border: '1px solid var(--border-color)',
                  fontSize: '1rem'
                }}
              >
                <option value="">Выберите объект</option>
                {objects.map(obj => (
                  <option key={obj.id} value={obj.id}>{obj.name}</option>
                ))}
              </select>
            </div>

            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                Описание работ/замечаний *
              </label>
              <textarea
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                required
                rows={5}
                style={{ 
                  width: '100%', 
                  padding: '0.75rem', 
                  borderRadius: '0.375rem', 
                  border: '1px solid var(--border-color)',
                  fontSize: '1rem',
                  resize: 'vertical'
                }}
                placeholder="Подробно опишите выполненные работы или обнаруженные замечания..."
              />
            </div>

            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                Погодные условия
              </label>
              <input
                type="text"
                value={formData.weatherConditions}
                onChange={(e) => setFormData({ ...formData, weatherConditions: e.target.value })}
                style={{ 
                  width: '100%', 
                  padding: '0.75rem', 
                  borderRadius: '0.375rem', 
                  border: '1px solid var(--border-color)',
                  fontSize: '1rem'
                }}
                placeholder="Например: ясно, +15°C"
              />
            </div>

            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                Координаты места
              </label>
              <div style={{ display: 'flex', gap: '0.75rem' }}>
                <input
                  type="text"
                  value={formData.latitude}
                  onChange={(e) => setFormData({ ...formData, latitude: e.target.value })}
                  placeholder="Широта"
                  style={{ 
                    flex: 1,
                    padding: '0.75rem', 
                    borderRadius: '0.375rem', 
                    border: '1px solid var(--border-color)',
                    fontSize: '1rem'
                  }}
                />
                <input
                  type="text"
                  value={formData.longitude}
                  onChange={(e) => setFormData({ ...formData, longitude: e.target.value })}
                  placeholder="Долгота"
                  style={{ 
                    flex: 1,
                    padding: '0.75rem', 
                    borderRadius: '0.375rem', 
                    border: '1px solid var(--border-color)',
                    fontSize: '1rem'
                  }}
                />
                <button 
                  type="button" 
                  onClick={handleGetLocation}
                  className="btn btn-secondary"
                >
                  📍 GPS
                </button>
              </div>
            </div>

            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                Фото/Видео
              </label>
              <div style={{ 
                border: '2px dashed var(--border-color)', 
                borderRadius: '0.5rem', 
                padding: '2rem',
                textAlign: 'center',
                cursor: 'pointer'
              }}>
                <p style={{ color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                  Перетащите файлы сюда или нажмите для выбора
                </p>
                <input type="file" multiple accept="image/*,video/*" style={{ display: 'none' }} id="media-upload" />
                <label htmlFor="media-upload" className="btn btn-primary">
                  Выбрать файлы
                </label>
              </div>
            </div>

            <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem' }}>
              <button type="submit" className="btn btn-primary">
                💾 Сохранить отчёт
              </button>
              <button type="button" className="btn btn-secondary">
                📄 Сгенерировать акт с QR
              </button>
            </div>
          </div>
        </form>
      </div>

      <div className="card" style={{ marginTop: '1.5rem' }}>
        <h3 className="card-title">💡 Подсказки</h3>
        <ul style={{ paddingLeft: '1.5rem', color: 'var(--text-secondary)', lineHeight: '1.8' }}>
          <li>Используйте GPS для точной привязки координат</li>
          <li>Добавляйте фотографии для наглядности отчёта</li>
          <li>При отсутствии интернета отчёт сохранится локально и синхронизируется позже</li>
          <li>QR-код акта позволяет быстро получить доступ к документу</li>
        </ul>
      </div>
    </div>
  )
}

export default FieldReport
