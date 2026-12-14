
import { useState } from 'react'
import {
  MapContainer,
  TileLayer,
  Marker,
  Polyline,
  Popup,
  useMap
} from 'react-leaflet'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import './App.css'

// Different colours for alternative routes
const routeColors = ['#2563eb', '#16a34a', '#ea580c']

// Fix default Leaflet marker icons in Vite
const originIcon = new L.Icon({
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
})

const destinationIcon = new L.Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
})

// Convert ORS coordinates into Leaflet coordinates
function convertCoordinates(geometry) {
  return geometry.map(([longitude, latitude]) => [
    latitude,
    longitude
  ])
}

// Adjust the map to show the available routes
function MapBounds({ routes, selectedRoute }) {
  const map = useMap()

  const visibleRoutes = selectedRoute
    ? [selectedRoute]
    : routes

  const positions = visibleRoutes.flatMap(route =>
    convertCoordinates(route.geometry)
  )

  if (positions.length > 0) {
    const bounds = L.latLngBounds(positions)
    map.fitBounds(bounds, { padding: [40, 40] })
  }

  return null
}

function App() {
  const [formData, setFormData] = useState({
    origin: '',
    destination: '',
    departureTime: '',
    loadWeight: ''
  })

  const [routes, setRoutes] = useState([])
  const [selectedRouteId, setSelectedRouteId] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  function handleChange(event) {
    const { name, value } = event.target

    setFormData({
      ...formData,
      [name]: value
    })
  }

  async function handleSubmit(event) {
    event.preventDefault()

    setLoading(true)
    setError('')
    setRoutes([])
    setSelectedRouteId(null)

    try {
      const response = await fetch(
        'http://127.0.0.1:8000/api/routes/',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            origin: formData.origin,
            destination: formData.destination,
            departureTime: formData.departureTime,
            loadWeight: Number(formData.loadWeight)
          })
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Unable to generate routes.')
      }

      if (!data.routes || data.routes.length === 0) {
        throw new Error('No routes were returned.')
      }

      setRoutes(data.routes)
      setSelectedRouteId(data.routes[0].id)

    } catch (error) {
      setError(error.message)
    } finally {
      setLoading(false)
    }
  }

  function formatDuration(hours) {
    const totalMinutes = Math.round(hours * 60)
    const wholeHours = Math.floor(totalMinutes / 60)
    const minutes = totalMinutes % 60

    return `${wholeHours} hr ${minutes} min`
  }

  const selectedRoute = routes.find(
    route => route.id === selectedRouteId
  )

  const originPosition = routes.length > 0
    ? convertCoordinates(routes[0].geometry)[0]
    : null

  const destinationPosition = routes.length > 0
    ? convertCoordinates(routes[0].geometry).slice(-1)[0]
    : null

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
            <p>Enter your journey details to find available routes.</p>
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
                <label htmlFor="departureTime">
                  Departure Date & Time
                </label>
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

            <button
              type="submit"
              className="submit-button"
              disabled={loading}
            >
              {loading ? 'Finding Routes...' : 'Generate Routes'}
            </button>

          </form>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}
        </section>

        {routes.length > 0 && (
          <section className="result-section">

            <h2>Available Routes</h2>

            <p className="route-description">
              {formData.origin} to {formData.destination}
            </p>

            <div className="route-list">

              {routes.map((route, index) => (
                <button
                  type="button"
                  key={route.id}
                  className={`route-card ${
                    selectedRouteId === route.id ? 'selected' : ''
                  }`}
                  onClick={() => setSelectedRouteId(route.id)}
                >
                  <div className="route-card-heading">
                    <h3>{route.name}</h3>

                    <span
                      className="route-color"
                      style={{
                        backgroundColor: routeColors[index % routeColors.length]
                      }}
                    />
                  </div>

                  <div className="route-info">
                    <div>
                      <span>Distance</span>
                      <strong>{route.distance_km} km</strong>
                    </div>

                    <div>
                      <span>Estimated travel time</span>
                      <strong>
                        {formatDuration(route.duration_hours)}
                      </strong>
                    </div>
                  </div>

                  {selectedRouteId === route.id && (
                    <span className="selected-label">
                      Selected Route
                    </span>
                  )}
                </button>
              ))}

            </div>

            <div className="map-section">
              <h2>Route Map</h2>

              <div className="map-container">
                <MapContainer
                  center={originPosition}
                  zoom={6}
                  scrollWheelZoom={true}
                  className="route-map"
                >

                  <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                  />

                  <MapBounds
                    routes={routes}
                    selectedRoute={selectedRoute}
                  />

                  {originPosition && (
                    <Marker
                      position={originPosition}
                      icon={originIcon}
                    >
                      <Popup>
                        Origin: {formData.origin}
                      </Popup>
                    </Marker>
                  )}

                  {destinationPosition && (
                    <Marker
                      position={destinationPosition}
                      icon={destinationIcon}
                    >
                      <Popup>
                        Destination: {formData.destination}
                      </Popup>
                    </Marker>
                  )}

                  {routes.map((route, index) => (
                    <Polyline
                      key={route.id}
                      positions={convertCoordinates(route.geometry)}
                      pathOptions={{
                        color: routeColors[index % routeColors.length],
                        weight: selectedRouteId === route.id ? 7 : 4,
                        opacity: selectedRouteId === route.id ? 1 : 0.45
                      }}
                    >
                      <Popup>
                        <strong>{route.name}</strong>
                        <br />
                        Distance: {route.distance_km} km
                        <br />
                        Duration: {formatDuration(route.duration_hours)}
                      </Popup>
                    </Polyline>
                  ))}

                </MapContainer>
              </div>
            </div>

          </section>
        )}

      </main>
    </div>
  )
}

export default App
