import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import Repositories from './pages/Repositories'
import Findings from './pages/Findings'
import Reports from './pages/Reports'
import Settings from './pages/Settings'
import './App.css'

function App() {
  const [darkMode, setDarkMode] = useState(false)

  const toggleDarkMode = () => {
    setDarkMode(!darkMode)
  }

  useEffect(() => {
    document.body.className = darkMode ? 'dark-mode' : 'light-mode'
  }, [darkMode])

  return (
    <Router>
      <div className={`app-container ${darkMode ? 'dark-mode' : 'light-mode'}`}>
        <header className="app-header">
          <div className="header-content">
            <h1 className="app-title">AI Security Auditor</h1>
            <nav className="main-nav">
              <ul className="nav-list">
                <li className="nav-item">
                  <Link to="/" className="nav-link">Dashboard</Link>
                </li>
                <li className="nav-item">
                  <Link to="/repositories" className="nav-link">Repositories</Link>
                </li>
                <li className="nav-item">
                  <Link to="/findings" className="nav-link">Findings</Link>
                </li>
                <li className="nav-item">
                  <Link to="/reports" className="nav-link">Reports</Link>
                </li>
                <li className="nav-item">
                  <Link to="/settings" className="nav-link">Settings</Link>
                </li>
              </ul>
            </nav>
            <div className="header-actions">
              <button className="theme-toggle" onClick={toggleDarkMode}>
                {darkMode ? '☀️ Light Mode' : '🌙 Dark Mode'}
              </button>
            </div>
          </div>
        </header>

        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/repositories" element={<Repositories />} />
            <Route path="/findings" element={<Findings />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>

        <footer className="app-footer">
          <p>© {new Date().getFullYear()} AI Security Auditor. All rights reserved.</p>
          <p>Built with React, Python, and AI-powered security analysis.</p>
        </footer>
      </div>
    </Router>
  )
}

export default App