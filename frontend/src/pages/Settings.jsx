import React, { useState } from 'react'
import '../styles/Settings.css'

const Settings = () => {
  const [settings, setSettings] = useState({
    scanDepth: 5,
    maxFileSize: 10,
    includeNodeModules: false,
    includeTestFiles: true,
    enableLLM: true,
    llmProvider: 'mock',
    severityThreshold: 'medium',
    emailNotifications: false,
    notificationEmail: '',
    darkMode: false,
    autoUpdate: true
  })

  const [apiKey, setApiKey] = useState('')
  const [saving, setSaving] = useState(false)
  const [saveStatus, setSaveStatus] = useState(null)

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target
    setSettings(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }))
  }

  const handleApiKeyChange = (e) => {
    setApiKey(e.target.value)
  }

  const handleSaveSettings = (e) => {
    e.preventDefault()
    setSaving(true)
    setSaveStatus(null)

    // Simulate API call to save settings
    setTimeout(() => {
      setSaving(false)
      setSaveStatus({
        success: true,
        message: 'Settings saved successfully!'
      })

      // Clear status after 3 seconds
      setTimeout(() => {
        setSaveStatus(null)
      }, 3000)
    }, 1500)
  }

  const handleResetSettings = () => {
    // Reset to default settings
    setSettings({
      scanDepth: 5,
      maxFileSize: 10,
      includeNodeModules: false,
      includeTestFiles: true,
      enableLLM: true,
      llmProvider: 'mock',
      severityThreshold: 'medium',
      emailNotifications: false,
      notificationEmail: '',
      darkMode: false,
      autoUpdate: true
    })
    setApiKey('')
    setSaveStatus({
      success: true,
      message: 'Settings reset to defaults!'
    })
  }

  return (
    <div className="settings-container">
      <h2 className="page-title">Application Settings</h2>

      <form onSubmit={handleSaveSettings} className="settings-form">
        <div className="settings-section">
          <h3>Scan Configuration</h3>
          <div className="setting-group">
            <label htmlFor="scanDepth">Scan Depth (directory levels):</label>
            <input
              type="range"
              id="scanDepth"
              name="scanDepth"
              min="1"
              max="10"
              value={settings.scanDepth}
              onChange={handleInputChange}
            />
            <span className="range-value">{settings.scanDepth}</span>
          </div>

          <div className="setting-group">
            <label htmlFor="maxFileSize">Maximum File Size (MB):</label>
            <input
              type="range"
              id="maxFileSize"
              name="maxFileSize"
              min="1"
              max="50"
              value={settings.maxFileSize}
              onChange={handleInputChange}
            />
            <span className="range-value">{settings.maxFileSize} MB</span>
          </div>

          <div className="setting-group checkbox-group">
            <input
              type="checkbox"
              id="includeNodeModules"
              name="includeNodeModules"
              checked={settings.includeNodeModules}
              onChange={handleInputChange}
            />
            <label htmlFor="includeNodeModules">Include node_modules directories</label>
          </div>

          <div className="setting-group checkbox-group">
            <input
              type="checkbox"
              id="includeTestFiles"
              name="includeTestFiles"
              checked={settings.includeTestFiles}
              onChange={handleInputChange}
            />
            <label htmlFor="includeTestFiles">Include test files in analysis</label>
          </div>
        </div>

        <div className="settings-section">
          <h3>AI & LLM Configuration</h3>
          <div className="setting-group checkbox-group">
            <input
              type="checkbox"
              id="enableLLM"
              name="enableLLM"
              checked={settings.enableLLM}
              onChange={handleInputChange}
            />
            <label htmlFor="enableLLM">Enable LLM-powered analysis</label>
          </div>

          {settings.enableLLM && (
            <>
              <div className="setting-group">
                <label htmlFor="llmProvider">LLM Provider:</label>
                <select
                  id="llmProvider"
                  name="llmProvider"
                  value={settings.llmProvider}
                  onChange={handleInputChange}
                >
                  <option value="mock">Mock (Demo)</option>
                  <option value="openai">OpenAI</option>
                  <option value="ollama">Ollama (Local)</option>
                  <option value="anthropic">Anthropic</option>
                </select>
              </div>

              {settings.llmProvider !== 'mock' && (
                <div className="setting-group">
                  <label htmlFor="apiKey">API Key:</label>
                  <input
                    type="password"
                    id="apiKey"
                    name="apiKey"
                    value={apiKey}
                    onChange={handleApiKeyChange}
                    placeholder="Enter your API key"
                  />
                  <p className="api-key-note">
                    Your API key will be stored securely and used for LLM requests.
                  </p>
                </div>
              )}
            </>
          )}
        </div>

        <div className="settings-section">
          <h3>Security & Notifications</h3>
          <div className="setting-group">
            <label htmlFor="severityThreshold">Minimum Severity to Report:</label>
            <select
              id="severityThreshold"
              name="severityThreshold"
              value={settings.severityThreshold}
              onChange={handleInputChange}
            >
              <option value="critical">Critical Only</option>
              <option value="high">High and Above</option>
              <option value="medium">Medium and Above</option>
              <option value="low">All Severities</option>
            </select>
          </div>

          <div className="setting-group checkbox-group">
            <input
              type="checkbox"
              id="emailNotifications"
              name="emailNotifications"
              checked={settings.emailNotifications}
              onChange={handleInputChange}
            />
            <label htmlFor="emailNotifications">Enable email notifications</label>
          </div>

          {settings.emailNotifications && (
            <div className="setting-group">
              <label htmlFor="notificationEmail">Notification Email:</label>
              <input
                type="email"
                id="notificationEmail"
                name="notificationEmail"
                value={settings.notificationEmail}
                onChange={handleInputChange}
                placeholder="your@email.com"
                required
              />
            </div>
          )}
        </div>

        <div className="settings-section">
          <h3>Application Preferences</h3>
          <div className="setting-group checkbox-group">
            <input
              type="checkbox"
              id="darkMode"
              name="darkMode"
              checked={settings.darkMode}
              onChange={handleInputChange}
            />
            <label htmlFor="darkMode">Enable Dark Mode</label>
          </div>

          <div className="setting-group checkbox-group">
            <input
              type="checkbox"
              id="autoUpdate"
              name="autoUpdate"
              checked={settings.autoUpdate}
              onChange={handleInputChange}
            />
            <label htmlFor="autoUpdate">Check for updates automatically</label>
          </div>
        </div>

        <div className="settings-actions">
          <button
            type="submit"
            className="save-btn"
            disabled={saving}
          >
            {saving ? 'Saving...' : 'Save Settings'}
          </button>

          <button
            type="button"
            className="reset-btn"
            onClick={handleResetSettings}
            disabled={saving}
          >
            Reset to Defaults
          </button>
        </div>

        {saveStatus && (
          <div className={`save-status ${saveStatus.success ? 'success' : 'error'}`}>
            {saveStatus.message}
          </div>
        )}
      </form>

      <div className="settings-info">
        <h3>Configuration Information</h3>
        <div className="info-section">
          <h4>Scan Configuration</h4>
          <p>Adjust scan depth and file size limits to optimize performance for your projects.</p>
          <p>Excluding node_modules and test files can significantly improve scan speed.</p>
        </div>

        <div className="info-section">
          <h4>LLM Configuration</h4>
          <p>LLM-powered analysis provides enhanced vulnerability explanations and remediation suggestions.</p>
          <p>For production use, configure a real LLM provider with your API key.</p>
          <p>Mock provider is for demonstration purposes only.</p>
        </div>

        <div className="info-section">
          <h4>Security Settings</h4>
          <p>Set severity thresholds to focus on the most critical issues.</p>
          <p>Email notifications can alert you to new critical findings.</p>
        </div>

        <div className="info-section">
          <h4>Performance Tips</h4>
          <ul className="performance-tips">
            <li>🚀 Start with shallower scan depth for large repositories</li>
            <li>📦 Exclude node_modules and build directories</li>
            <li>🔍 Use higher severity thresholds for initial scans</li>
            <li>⏱️ Schedule scans during off-peak hours</li>
            <li>💾 Regularly clear cache for updated results</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

export default Settings