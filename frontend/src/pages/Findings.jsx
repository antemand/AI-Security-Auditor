import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import '../styles/Findings.css'

const Findings = () => {
  const [findings, setFindings] = useState([
    {
      id: 'PY001',
      title: 'SQL Injection Vulnerability',
      severity: 'critical',
      file: 'app/main.py',
      line: 42,
      description: 'User input is directly concatenated into SQL queries without parameterization.',
      vulnerableCode: 'query = "SELECT * FROM users WHERE username = '" + username + "'"',
      secureCode: 'cursor.execute("SELECT * FROM users WHERE username = %s", (username,))',
      recommendation: 'Use parameterized queries with placeholders instead of string concatenation.',
      references: ['https://owasp.org/www-community/attacks/SQL_Injection'],
      status: 'open',
      dateFound: '2024-01-15'
    },
    {
      id: 'PY002',
      title: 'Hardcoded Secret',
      severity: 'high',
      file: 'config/settings.py',
      line: 15,
      description: 'Potential hardcoded secret found in source code.',
      vulnerableCode: 'API_KEY = "super_secret_key_12345"',
      secureCode: 'API_KEY = os.environ.get("API_KEY")',
      recommendation: 'Store secrets in environment variables or secret management systems.',
      references: ['https://owasp.org/www-project-top-ten/2017/A3_2017-Sensitive_Data_Exposure'],
      status: 'open',
      dateFound: '2024-01-15'
    },
    {
      id: 'PY003',
      title: 'Command Injection',
      severity: 'critical',
      file: 'utils/system.py',
      line: 28,
      description: 'User input is passed directly to shell commands without proper sanitization.',
      vulnerableCode: 'os.system("ls " + user_input)',
      secureCode: 'subprocess.run(["ls", user_input], shell=False)',
      recommendation: 'Use subprocess with explicit command lists and shell=False.',
      references: ['https://owasp.org/www-community/attacks/Command_Injection'],
      status: 'fixed',
      dateFound: '2024-01-10'
    }
  ])

  const [filter, setFilter] = useState('all')
  const [selectedFinding, setSelectedFinding] = useState(null)

  const filteredFindings = findings.filter(finding => {
    if (filter === 'all') return true
    return finding.status === filter
  })

  const getSeverityColor = (severity) => {
    const colors = {
      critical: '#f44336',
      high: '#ff5722',
      medium: '#ff9800',
      low: '#4caf50'
    }
    return colors[severity] || '#9e9e9e'
  }

  const getStatusColor = (status) => {
    const colors = {
      open: '#ff9800',
      fixed: '#4caf50',
      false_positive: '#9e9e9e'
    }
    return colors[status] || '#9e9e9e'
  }

  const handleMarkAsFixed = (id) => {
    setFindings(findings.map(finding =>
      finding.id === id ? { ...finding, status: 'fixed' } : finding
    ))
    if (selectedFinding?.id === id) {
      setSelectedFinding({ ...selectedFinding, status: 'fixed' })
    }
  }

  const handleMarkAsFalsePositive = (id) => {
    setFindings(findings.map(finding =>
      finding.id === id ? { ...finding, status: 'false_positive' } : finding
    ))
    if (selectedFinding?.id === id) {
      setSelectedFinding({ ...selectedFinding, status: 'false_positive' })
    }
  }

  return (
    <div className="findings-container">
      <h2 className="page-title">Security Findings</h2>

      <div className="findings-header">
        <div className="filter-controls">
          <label htmlFor="filter">Filter by status:</label>
          <select
            id="filter"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="all">All Findings</option>
            <option value="open">Open</option>
            <option value="fixed">Fixed</option>
            <option value="false_positive">False Positives</option>
          </select>
        </div>

        <div className="summary-stats">
          <span className="stat-item">
            Total: <strong>{findings.length}</strong>
          </span>
          <span className="stat-item">
            Open: <strong>{findings.filter(f => f.status === 'open').length}</strong>
          </span>
          <span className="stat-item">
            Fixed: <strong>{findings.filter(f => f.status === 'fixed').length}</strong>
          </span>
        </div>
      </div>

      <div className="findings-content">
        <div className="findings-list">
          <h3>Findings List</h3>

          {filteredFindings.length > 0 ? (
            <table className="findings-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Title</th>
                  <th>Severity</th>
                  <th>File</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredFindings.map((finding) => (
                  <tr
                    key={finding.id}
                    className={selectedFinding?.id === finding.id ? 'selected' : ''}
                    onClick={() => setSelectedFinding(finding)}
                  >
                    <td>{finding.id}</td>
                    <td>{finding.title}</td>
                    <td>
                      <span className="severity-badge" style={{ backgroundColor: getSeverityColor(finding.severity) }}>
                        {finding.severity.toUpperCase()}
                      </span>
                    </td>
                    <td>{finding.file}:{finding.line}</td>
                    <td>
                      <span className="status-badge" style={{ backgroundColor: getStatusColor(finding.status) }}>
                        {finding.status.replace('_', ' ')}
                      </span>
                    </td>
                    <td className="finding-actions">
                      {finding.status === 'open' && (
                        <>
                          <button
                            className="action-btn fix-btn"
                            onClick={(e) => {
                              e.stopPropagation()
                              handleMarkAsFixed(finding.id)
                            }}
                          >
                            Mark Fixed
                          </button>
                          <button
                            className="action-btn false-positive-btn"
                            onClick={(e) => {
                              e.stopPropagation()
                              handleMarkAsFalsePositive(finding.id)
                            }}
                          >
                            False Positive
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="no-findings">No findings match the current filter.</p>
          )}
        </div>

        <div className="finding-details">
          {selectedFinding ? (
            <>
              <h3>Finding Details: {selectedFinding.id}</h3>

              <div className="detail-section">
                <h4>Basic Information</h4>
                <div className="detail-grid">
                  <div className="detail-item">
                    <span className="detail-label">Title:</span>
                    <span className="detail-value">{selectedFinding.title}</span>
                  </div>
                  <div className="detail-item">
                    <span className="detail-label">Severity:</span>
                    <span className="detail-value">
                      <span className="severity-badge" style={{ backgroundColor: getSeverityColor(selectedFinding.severity) }}>
                        {selectedFinding.severity.toUpperCase()}
                      </span>
                    </span>
                  </div>
                  <div className="detail-item">
                    <span className="detail-label">File:</span>
                    <span className="detail-value">{selectedFinding.file}:{selectedFinding.line}</span>
                  </div>
                  <div className="detail-item">
                    <span className="detail-label">Status:</span>
                    <span className="detail-value">
                      <span className="status-badge" style={{ backgroundColor: getStatusColor(selectedFinding.status) }}>
                        {selectedFinding.status.replace('_', ' ')}
                      </span>
                    </span>
                  </div>
                  <div className="detail-item">
                    <span className="detail-label">Date Found:</span>
                    <span className="detail-value">{selectedFinding.dateFound}</span>
                  </div>
                </div>
              </div>

              <div className="detail-section">
                <h4>Description</h4>
                <p className="finding-description">{selectedFinding.description}</p>
              </div>

              <div className="detail-section">
                <h4>Vulnerable Code</h4>
                <div className="code-block vulnerable-code">
                  <pre>{selectedFinding.vulnerableCode}</pre>
                </div>
              </div>

              {selectedFinding.secureCode && (
                <div className="detail-section">
                  <h4>Recommended Secure Code</h4>
                  <div className="code-block secure-code">
                    <pre>{selectedFinding.secureCode}</pre>
                  </div>
                </div>
              )}

              <div className="detail-section">
                <h4>Recommendation</h4>
                <p className="finding-recommendation">{selectedFinding.recommendation}</p>
              </div>

              {selectedFinding.references && (
                <div className="detail-section">
                  <h4>References</h4>
                  <ul className="references-list">
                    {selectedFinding.references.map((ref, index) => (
                      <li key={index}>
                        <a href={ref} target="_blank" rel="noopener noreferrer" className="reference-link">
                          {ref}
                        </a>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {selectedFinding.status === 'open' && (
                <div className="detail-actions">
                  <button
                    className="action-btn fix-btn"
                    onClick={() => handleMarkAsFixed(selectedFinding.id)}
                  >
                    Mark as Fixed
                  </button>
                  <button
                    className="action-btn false-positive-btn"
                    onClick={() => handleMarkAsFalsePositive(selectedFinding.id)}
                  >
                    Mark as False Positive
                  </button>
                </div>
              )}
            </>
          ) : (
            <div className="no-selection">
              <p>Select a finding from the list to view details.</p>
            </div>
          )}
        </div>
      </div>

      <div className="findings-tips">
        <h3>Security Findings Management Tips</h3>
        <ul className="tips-list">
          <li>🔍 Review critical findings first</li>
          <li>🛠️ Implement fixes systematically</li>
          <li>📝 Document false positives for future reference</li>
          <li>🔄 Regularly re-scan after making changes</li>
          <li>📊 Track progress with security score improvements</li>
        </ul>
      </div>
    </div>
  )
}

export default Findings