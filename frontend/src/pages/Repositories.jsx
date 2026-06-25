import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import '../styles/Repositories.css'

const Repositories = () => {
  const [repositories, setRepositories] = useState([
    {
      id: 1,
      name: 'backend-service',
      path: '/path/to/backend',
      language: 'Python',
      lastScan: '2024-01-15',
      findings: 8,
      status: 'scanned'
    },
    {
      id: 2,
      name: 'frontend-app',
      path: '/path/to/frontend',
      language: 'JavaScript',
      lastScan: '2024-01-10',
      findings: 15,
      status: 'scanned'
    },
    {
      id: 3,
      name: 'api-gateway',
      path: '/path/to/gateway',
      language: 'Python',
      lastScan: '2024-01-05',
      findings: 5,
      status: 'scanned'
    }
  ])

  const [newRepo, setNewRepo] = useState({
    name: '',
    path: '',
    language: 'Python'
  })

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setNewRepo(prev => ({ ...prev, [name]: value }))
  }

  const handleAddRepository = (e) => {
    e.preventDefault()
    if (!newRepo.name || !newRepo.path) return

    const newRepository = {
      id: repositories.length + 1,
      name: newRepo.name,
      path: newRepo.path,
      language: newRepo.language,
      lastScan: 'Not scanned',
      findings: 0,
      status: 'pending'
    }

    setRepositories([...repositories, newRepository])
    setNewRepo({ name: '', path: '', language: 'Python' })
  }

  const handleScanRepository = (id) => {
    // In a real app, this would trigger the backend scan
    setRepositories(repositories.map(repo =>
      repo.id === id ? { ...repo, status: 'scanning' } : repo
    ))

    // Simulate scan completion
    setTimeout(() => {
      setRepositories(repositories.map(repo =>
        repo.id === id ? {
          ...repo,
          status: 'scanned',
          lastScan: new Date().toISOString().split('T')[0],
          findings: Math.floor(Math.random() * 10) + 1
        } : repo
      ))
    }, 2000)
  }

  return (
    <div className="repositories-container">
      <h2 className="page-title">Repository Management</h2>

      <div className="add-repository-form">
        <h3>Add New Repository</h3>
        <form onSubmit={handleAddRepository}>
          <div className="form-group">
            <label htmlFor="name">Repository Name:</label>
            <input
              type="text"
              id="name"
              name="name"
              value={newRepo.name}
              onChange={handleInputChange}
              placeholder="e.g., backend-service"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="path">Repository Path:</label>
            <input
              type="text"
              id="path"
              name="path"
              value={newRepo.path}
              onChange={handleInputChange}
              placeholder="e.g., /path/to/repository"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="language">Primary Language:</label>
            <select
              id="language"
              name="language"
              value={newRepo.language}
              onChange={handleInputChange}
            >
              <option value="Python">Python</option>
              <option value="JavaScript">JavaScript</option>
              <option value="TypeScript">TypeScript</option>
              <option value="Java">Java</option>
              <option value="C#">C#</option>
              <option value="Go">Go</option>
              <option value="Rust">Rust</option>
            </select>
          </div>

          <button type="submit" className="add-btn">
            Add Repository
          </button>
        </form>
      </div>

      <div className="repositories-list">
        <h3>Your Repositories</h3>

        {repositories.length > 0 ? (
          <table className="repositories-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Path</th>
                <th>Language</th>
                <th>Last Scan</th>
                <th>Findings</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {repositories.map((repo) => (
                <tr key={repo.id}>
                  <td>{repo.name}</td>
                  <td className="repo-path">{repo.path}</td>
                  <td>{repo.language}</td>
                  <td>{repo.lastScan}</td>
                  <td className={`findings-count ${repo.findings > 5 ? 'high-findings' : ''}`}>
                    {repo.findings}
                  </td>
                  <td>
                    <span className={`status-badge ${repo.status}`}>
                      {repo.status === 'scanning' ? 'Scanning...' : repo.status}
                    </span>
                  </td>
                  <td className="repo-actions">
                    <button
                      className="scan-btn"
                      onClick={() => handleScanRepository(repo.id)}
                      disabled={repo.status === 'scanning'}
                    >
                      {repo.status === 'scanning' ? 'Scanning...' : 'Scan'}
                    </button>
                    <Link to="/findings" className="view-btn">
                      View Findings
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="no-repositories">
            <p>No repositories added yet.</p>
            <p>Add a repository using the form above to get started.</p>
          </div>
        )}
      </div>

      <div className="repository-tips">
        <h3>Repository Scanning Tips</h3>
        <ul className="tips-list">
          <li>📁 Use absolute paths for local repositories</li>
          <li>🔒 Ensure you have read permissions for the repository</li>
          <li>🚀 Scans may take time for large codebases</li>
          <li>📊 Results are cached for 24 hours</li>
          <li>🔄 Regular scanning helps track security improvements</li>
        </ul>
      </div>
    </div>
  )
}

export default Repositories