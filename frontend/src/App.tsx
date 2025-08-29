import { useState } from 'react'
import './App.css'

interface Violation {
  ruleId: string
  message: string
  element: string
  selector: string
  codeSnippet: string
}

function App() {
  const [htmlInput, setHtmlInput] = useState('')
  const [violations, setViolations] = useState<Violation[]>([])
  const [selectedViolation, setSelectedViolation] = useState<Violation | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async () => {
    if (!htmlInput.trim()) return // skip if no HTML entered

    setIsLoading(true)
    setError(null)
    setViolations([])
    setSelectedViolation(null)

    try {
      const response = await fetch('http://localhost:8000/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ html: htmlInput }), // send HTML to backend for analysis
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data = await response.json()
      setViolations(data) // store violations returned from backend
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to analyze HTML')
    } finally {
      setIsLoading(false)
    }
  }

  const handleViolationClick = (violation: Violation) => {
    setSelectedViolation(violation) // highlight clicked violation and show full snippet
  }

  const truncateSnippet = (snippet: string, maxLength: number = 100) => {
    return snippet.length > maxLength ? snippet.substring(0, maxLength) + '...' : snippet // cut long code snippets
  }

  return (
    <div className="app">
      <h1>ADA Compliance Checker</h1>
      
      <div className="main-content">
        <div className="left-column">
          <div className="input-section">
            <label htmlFor="html-input">HTML Content:</label>
            <textarea
              id="html-input"
              value={htmlInput}
              onChange={(e) => setHtmlInput(e.target.value)}
              placeholder="Paste your HTML content here..."
              rows={15}
            />
            <button 
              onClick={handleSubmit} 
              disabled={isLoading || !htmlInput.trim()}
            >
              {isLoading ? 'Analyzing...' : 'Analyze HTML'}
            </button>
          </div>

          {selectedViolation && (
            <div className="selected-violation">
              <h3>Selected Violation:</h3>
              <pre>{selectedViolation.codeSnippet}</pre>
            </div>
          )}
        </div>

        <div className="right-column">
          <h2>Accessibility Violations</h2>
          
          {error && (
            <div className="error-message">
              <p>Error: {error}</p>
              <p>Make sure the backend server is running at http://localhost:8000</p>
            </div>
          )}

          {violations.length === 0 && !error && !isLoading && (
            <p className="no-violations">No violations found. Your HTML is accessible!</p>
          )}

          {violations.length > 0 && (
            <div className="violations-list">
              {violations.map((violation, index) => (
                <div 
                  key={index} 
                  className={`violation-item ${selectedViolation === violation ? 'selected' : ''}`}
                  onClick={() => handleViolationClick(violation)}
                >
                  <div className="violation-header">
                    <span className="rule-id">{violation.ruleId}</span>
                    <span className="element-type">{violation.element}</span>
                  </div>
                  <p className="violation-message">{violation.message}</p>
                  <pre className="violation-snippet">
                    {truncateSnippet(violation.codeSnippet)}
                  </pre>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App
