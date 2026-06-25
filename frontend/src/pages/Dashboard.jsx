import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import '../styles/Dashboard.css'

const Dashboard = () => {
  const [stats, setStats] = useState({
    totalRepositories: 0,
    totalFindings: 0,
    criticalFindings: 0,
    highFindings: 0,
    mediumFindings: 0,
    lowFindings: 0,
    securityScore: 0,
    filesScanned: 0,
    linesAnalyzed: 0
  })

  const [recentScans, setRecentScans] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // Mock data for demonstration
  useEffect(() => {
    // Simulate API call
    const fetchDashboardData = async () => {
      try {
        setLoading(true)

        // Mock API response
        const mockData = {
          stats: {
            totalRepositories: 5,
            totalFindings: 23,
            criticalFindings: 2,
            highFindings: 8,
            mediumFindings: 10,
            lowFindings: 3,
            securityScore: 85,
            filesScanned: 42,
            linesAnalyzed: 12500
          },
          recentScans: [
            {
              id: 1,
              repository: 'backend-service',
              date: '2024-01-15',
              findings: 8,
              score: 92,
              status: 'completed'
            },
            {
              id: 2,
              repository: 'frontend-app',
              date: '2024-01-10',
              findings: 15,
              score: 78,
              status: 'completed'
            },
            {
              id: 3,
              repository: 'api-gateway',
              date: '2024-01-05',
              findings: 5,
              score: 95,
              status: 'completed'
            }
          ]
        }

        setStats(mockData.stats)
        setRecentScans(mockData.recentScans)
        setLoading(false)
      } catch (err) {
        setError('Failed to fetch dashboard data')
        setLoading(false)
        console.error('Dashboard data fetch error:', err)
      }
    }

    fetchDashboardData()
  }, [])

  const getSecurityScoreColor = (score) => {
    if (score >= 90) return '#4caf50' // Green
    if (score >= 70) return '#ff9800' // Orange
    return '#f44336' // Red
  }

  const getSeverityColor = (severity) => {
    const severityColors = {
      critical: '#f44336',
      high: '#ff5722',
      medium: '#ff9800',
      low: '#4caf50'
    }
    return severityColors[severity] || '#9e9e9e'
  }

  if (loading) {
    return (
      <div className="dashboard-loading">
        <div className="spinner"></div>
        <p>Loading dashboard data...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="dashboard-error">
        <p className="error-message">{error}</p>
        <button onClick={() => window.location.reload()} className="retry-button">
          Retry
        </button>
      </div>
    )
  }

  return (
    <div className="dashboard-container">
      <h2 className="dashboard-title">Security Overview</h2>

      <div className="stats-grid">
        <div className="stat-card" style={{ borderTop: `4px solid ${getSecurityScoreColor(stats.securityScore)}` }}>
          <div className="stat-icon">🛡️</div>
          <div className="stat-value">{stats.securityScore}</div>
          <div className="stat-label">Security Score</div>
          <div className="stat-subtext">Out of 100</div>
        </div>

        <div className="stat-card" style={{ borderTop: '4px solid #2196f3' }}>
          <div className="stat-icon">📁</div>
          <div className="stat-value">{stats.totalRepositories}</div>
          <div className="stat-label">Repositories</div>
          <div className="stat-subtext">Scanned repositories</div>
        </div>

        <div className="stat-card" style={{ borderTop: '4px solid #f44336' }}>
          <div className="stat-icon">⚠️</div>
          <div className="stat-value">{stats.totalFindings}</div>
          <div className="stat-label">Total Findings</div>
          <div className="stat-subtext">Security issues found</div>
        </div>

        <div className="stat-card" style={{ borderTop: '4px solid #4caf50' }}>
          <div className="stat-icon">📝</div>
          <div className="stat-value">{stats.filesScanned}</div>
          <div className="stat-label">Files Scanned</div>
          <div className="stat-subtext">Source files analyzed</div>
        </div>
      </div>

      <div className="charts-section">
        <div className="severity-chart">
          <h3>Severity Distribution</h3>
          <div className="severity-bars">
            <div className="severity-bar" style={{ width: `${(stats.criticalFindings / stats.totalFindings * 100) || 0}%`, backgroundColor: getSeverityColor('critical') }}>
              <span>Critical: {stats.criticalFindings}</span>
            </div>
            <div className="severity-bar" style={{ width: `${(stats.highFindings / stats.totalFindings * 100) || 0}%`, backgroundColor: getSeverityColor('high') }}>
              <span>High: {stats.highFindings}</span>
            </div>
            <div className="severity-bar" style={{ width: `${(stats.mediumFindings / stats.totalFindings * 100) || 0}%`, backgroundColor: getSeverityColor('medium') }}>
              <span>Medium: {stats.mediumFindings}</span>
            </div>
            <div className="severity-bar" style={{ width: `${(stats.lowFindings / stats.totalFindings * 100) || 0}%`, backgroundColor: getSeverityColor('low') }}>
              <span>Low: {stats.lowFindings}</span>
            </div>
          </div>
        </div>

        <div className="score-gauge">
          <h3>Security Score</h3>
          <div className="gauge-container">
            <div className="gauge" style={{ '--score': stats.securityScore }}>
              <div className="gauge-value">{stats.securityScore}/100</div>
            </div>
            <div className="score-legend">
              <div className="legend-item">
                <span className="legend-color" style={{ backgroundColor: '#f44336' }}></span>
                <span>0-69: Poor</span>
              </div>
              <div className="legend-item">
                <span className="legend-color" style={{ backgroundColor: '#ff9800' }}></span>
                <span>70-89: Good</span>
              </div>
              <div className="legend-item">
                <span className="legend-color" style={{ backgroundColor: '#4caf50' }}></span>
                <span>90-100: Excellent</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="recent-scans">
        <h3>Recent Security Scans</h3>
        {recentScans.length > 0 ? (
          <table className="scans-table">
            <thead>
              <tr>
                <th>Repository</th>
                <th>Date</th>
                <th>Findings</th>
                <th>Score</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {recentScans.map((scan) => (
                <tr key={scan.id}>
                  <td>{scan.repository}</td>
                  <td>{scan.date}</td>
                  <td className={`findings-count ${scan.findings > 10 ? 'high-findings' : ''}`}>
                    {scan.findings}
                  </td>
                  <td>
                    <span className="score-badge" style={{ backgroundColor: getSecurityScoreColor(scan.score) }}>
                      {scan.score}
                    </span>
                  </td>
                  <td>
                    <span className={`status-badge ${scan.status}`}>
                      {scan.status}
                    </span>
                  </td>
                  <td>
                    <Link to="/findings" className="view-details">
                      View Details
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="no-scans">No recent scans available.</p>
        )}
      </div>

      <div className="quick-actions">
        <h3>Quick Actions</h3>
        <div className="actions-grid">
          <Link to="/repositories" className="action-card scan-action">
            <div className="action-icon">🔍</div>
            <div className="action-label">New Scan</div>
          </Link>
          <Link to="/findings" className="action-card findings-action">
            <div className="action-icon">⚠️</div>
            <div className="action-label">View Findings</div>
          </Link>
          <Link to="/reports" className="action-card report-action">
            <div className="action-icon">📊</div>
            <div className="action-label">Generate Report</div>
          </Link>
          <Link to="/settings" className="action-card settings-action">
            <div className="action-icon">⚙️</div>
            <div className="action-label">Settings</div>
          </Link>
        </div>
      </div>
    </div>
  )
}

export default Dashboard