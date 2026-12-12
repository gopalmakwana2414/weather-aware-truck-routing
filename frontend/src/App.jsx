
import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [status, setStatus] = useState('Checking connection...')
  const [message, setMessage] = useState('')

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/health/')
      .then((response) => {
        if (!response.ok) {
          throw new Error('Backend connection failed')
        }
        return response.json()
      })
      .then((data) => {
        setStatus('Connected')
        setMessage(data.message)
      })
      .catch(() => {
        setStatus('Not connected')
        setMessage('Unable to connect to the Django server.')
      })
  }, [])

  return (
    <div className="app">
      <header className="header">
        <h1>Weather-Aware Truck Routing</h1>
        <p>Plan safer and smarter truck journeys.</p>
      </header>

      <main className="main">
        <div className="status-card">
          <h2>Backend Connection</h2>

          <div className="status">
            <span
              className={
                status === 'Connected' ? 'status-dot online' : 'status-dot offline'
              }
            ></span>

            <span>{status}</span>
          </div>

          <p>{message}</p>
        </div>
      </main>
    </div>
  )
}

export default App
