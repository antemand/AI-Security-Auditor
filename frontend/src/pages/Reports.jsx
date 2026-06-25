import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import '../styles/Reports.css'

const Reports = () => {
  const [reports, setReports] = useState([
    {
      id: 1,
      title: 'Security Audit Report - January 2024',
      type: 'PDF',
      date: '2024-01-15',
      size: '2.3 MB',
      findings: 23,
      score: 85,
      status: 'completed'
    },
    {
      id: 2,
      title: 'Compliance Report - Q4 2023',
      type: 'HTML',
      date: '2023-12-20',
      size: '1.8 MB',
      findings: 18,
      score: 88,
      status: 'completed'
    },
    {
      id: 3,
      title: 'Penetration Test Results',
      type: 'JSON',
      date: '2023-11-10',
      size: '0.5 MB',
      findings: 12,
      score: 92,
      status: 'completed'
    }
  ])

  const [reportType, setReportType] = useState('pdf')
  const [generating, setGenerating] = useState(false)

  const handleGenerateReport = () => {
    setGenerating(true)

    // Simulate report generation
    setTimeout(() => {
      const newReport = {
        id: reports.length + 1,
        title: `Security Audit Report - ${new Date().toLocaleDateString()}`,
        type: reportType.toUpperCase(),
        date: new Date().toISOString().split('T')[0],
        size: `${(Math.random() * 3 + 1).toFixed(1)} MB`,
        findings: Math.floor(Math.random() * 30) + 5,
        score: Math.floor(Math.random() * 20) + 70,
        status: 'completed'
      }

      setReports([newReport, ...reports])
      setGenerating(false)
    }, 3000)
  }

  const getReportIcon = (type) => {
    const icons = {
      PDF: '📄',
      HTML: '🌐',
      JSON: '📊',
      CSV: '📋'
    }
    return icons[type.toUpperCase()] || '📁'
  }

  return (
    <div className="reports-container">
      <h2 className="page-title">Security Reports</h2>

      <div className="generate-report-section">
        <h3>Generate New Report</h3>
        <div className="report-options">
          <div className="option-group">
            <label htmlFor="reportType">Report Type:</label>
            <select
              id="reportType"
              value={reportType}
              onChange={(e) => setReportType(e.target.value)}
              disabled={generating}
            >
              <option value="pdf">PDF Report</option>
              <option value="html">HTML Report</option>
              <option value="json">JSON Report</option>
              <option value="csv">CSV Report</option>
            </select>
          </div>

          <button
            className="generate-btn"
            onClick={handleGenerateReport}
            disabled={generating}
          >
            {generating ? 'Generating...' : 'Generate Report'}
          </button>
        </div>

        {generating && (
          <div className="generation-status">
            <div className="spinner"></div>
            <p>Generating your security report...</p>
            <p>This may take a few minutes depending on the report size.</p>
          </div>
        )}
      </div>

      <div className="reports-list">
        <h3>Generated Reports</h3>

        {reports.length > 0 ? (
          <table className="reports-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Type</th>
                <th>Date</th>
                <th>Findings</th>
                <th>Score</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {reports.map((report) => (
                <tr key={report.id}>
                  <td>
                    <div className="report-title">
                      <span className="report-icon">{getReportIcon(report.type)}</span>
                      <span>{report.title}</span>
                    </div>
                  </td>
                  <td>{report.type}</td>
                  <td>{report.date}</td>
                  <td className={`findings-count ${report.findings > 15 ? 'high-findings' : ''}`}>
                    {report.findings}
                  </td>
                  <td>
                    <span className="score-badge" style={{
                      backgroundColor: report.score >= 90 ? '#4caf50' :
                                      report.score >= 70 ? '#ff9800' : '#f44336'
                    }}>
                      {report.score}
                    </span>
                  </td>
                  <td>
                    <span className={`status-badge ${report.status}`}>
                      {report.status}
                    </span>
                  </td>
                  <td className="report-actions">
                    <a href="#" className="download-btn" download>
                      Download
                    </a>
                    <Link to="#" className="view-btn">
                      View
                    </Link>
                    <button className="delete-btn">Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="no-reports">
            <p>No reports generated yet.</p>
            <p>Generate your first security report using the form above.</p>
          </div>
        )}
      </div>

      <div className="report-types-info">
        <h3>Report Types Information</h3>
        <div className="report-types-grid">
          <div className="report-type-card">
            <div className="report-type-icon">📄</div>
            <h4>PDF Reports</h4>
            <p>Professional formatted reports for stakeholders and compliance purposes.</p>
            <p>Includes charts, tables, and detailed analysis.</p>
          </div>

          <div className="report-type-card">
            <div className="report-type-icon">🌐</div>
            <h4>HTML Reports</h4>
            <p>Interactive web-based reports with navigation and search capabilities.</p>
            <p>Great for sharing via web or email.</p>
          </div>

          <div className="report-type-card">
            <div className="report-type-icon">📊</div>
            <h4>JSON Reports</h4>
            <p>Machine-readable format for programmatic analysis and integration.</p>
            <p>Contains all raw data and findings.</p>
          </div>

          <div className="report-type-card">
            <div className="report-type-icon">📋</div>
            <h4>CSV Reports</h4>
            <p>Spreadsheet format for data analysis and import into other tools.</p>
            <p>Easy to filter and sort findings.</p>
          </div>
        </div>
      </div>

      <div className="reports-tips">
        <h3>Report Generation Tips</h3>
        <ul className="tips-list">
          <li>📊 Generate reports after completing security scans</li>
          <li>📄 Use PDF for formal documentation and compliance</li>
          <li>🌐 Use HTML for interactive web viewing</li>
          <li>📊 Use JSON for API integration and automation</li>
          <li>📋 Use CSV for data analysis and spreadsheets</li>
          <li>🔒 Store reports securely as they may contain sensitive information</li>
        </ul>
      </div>
    </div>
  )
}

export default Reports