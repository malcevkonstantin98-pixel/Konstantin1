import React, { useState } from 'react'
import { Routes, Route, Link } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import MapView from './pages/MapView'
import ObjectsList from './pages/ObjectsList'
import TasksPage from './pages/TasksPage'
import FieldReport from './components/FieldReport/FieldReport'

function App() {
  const [currentUser] = useState({
    id: 1,
    name: 'Тестовый пользователь',
    role: 'admin'
  })

  return (
    <div className="app-container">
      <header className="header">
        <h1>🏗️ СтройУправление</h1>
        <nav className="nav-links">
          <Link to="/">Дашборд</Link>
          <Link to="/map">Карта объектов</Link>
          <Link to="/objects">Объекты</Link>
          <Link to="/tasks">Задачи</Link>
          <Link to="/report">Полевой отчёт</Link>
        </nav>
        <div className="user-info">
          <span>{currentUser?.name}</span>
        </div>
      </header>

      <main className="main-content">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/map" element={<MapView />} />
          <Route path="/objects" element={<ObjectsList />} />
          <Route path="/tasks" element={<TasksPage />} />
          <Route path="/report" element={<FieldReport />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
