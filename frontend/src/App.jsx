
import { useState } from 'react'
import './App.css'

function App() {
  const [formData, setFormData] = useState({
    origin: '',
    destination: '',
    departureTime: '',
    loadWeight: '',
  })

  const [tripDetails, setTripDetails] = useState(null)

  function handleChange(event) {
    const { name, value } = event.target

    setFormData({
      ...formData,
      [name]: value,
    })
  }

  function handleSubmit(event) {
    event.preventDefault()

    setTripDetails({
      ...formData,
      loadWeight: Number(formData.loadWeight),
    })
  }

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>Weather-Aware Truck Routing</h1>
          <p>Plan safer and smarter truck journeys.</p>
        </div>
      </header>

      <main className="main">
        <section className="form-section">
          <div className="section-heading">
            <h2>Plan Your Trip</h2>
            <p>Enter your journey details to get started.</p>
          </div>

          <form onSubmit={handleSubmit}>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="origin">Origin</label>
                <input
                  type="text"
                  id="origin"
                  name="origin"
                  placeholder="Enter starting location"
                  value={formData.origin}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="destination">Destination</label>
                <input
                  type="text"
                  id="destination"
                  name="destination"
                  placeholder="Enter destination"
                  value={formData.destination}
                  onChange={handleChange}
                  required
                />
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="departureTime">Departure Date & Time</label>
                <input
                  type="datetime-local"
                  id="departureTime"
                  name="departureTime"
                  value={formData.departureTime}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="loadWeight">Load Weight (lbs)</label>
                <input
                  type="number"
                  id="loadWeight"
                  name="loadWeight"
                  placeholder="Enter load weight"
                  min="1"
                  step="1"
                  value={formData.loadWeight}
                  onChange={handleChange}
                  required
                />
              </div>
            </div>

            <button type="submit" className="submit-button">
              Save Trip Details
            </button>
          </form>
        </section>

        {tripDetails && (
          <section className="result-section">
            <h2>Trip Details</h2>

            <div className="trip-details">
              <p>
                <strong>Origin:</strong> {tripDetails.origin}
              </p>

              <p>
                <strong>Destination:</strong> {tripDetails.destination}
              </p>

              <p>
                <strong>Departure:</strong>{' '}
                {new Date(tripDetails.departureTime).toLocaleString()}
              </p>

              <p>
                <strong>Load Weight:</strong>{' '}
                {tripDetails.loadWeight.toLocaleString()} lbs
              </p>
            </div>

            <p className="next-message">
              Trip details saved. Route calculation will be available in the
              next development step.
            </p>
          </section>
        )}
      </main>
    </div>
  )
}

export default App
