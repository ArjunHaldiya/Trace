import { useState, useEffect } from "react"
import axios from "axios"
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, ReferenceLine, BarChart, Bar, Legend
} from "recharts"

const API = "http://localhost:8000/api"
const WS_BASE = "ws://localhost:8001/ws/vehicles"

const severityColor = {
  critical: "#ef4444",
  high: "#f97316",
  normal: "#6b7280",
  low: "#22c55e"
}

function VehicleList({ onSelect, selected }) {
  const [vehicles, setVehicles] = useState([])
  const [error, setError] = useState(null)

  useEffect(() => {
    axios.get(`${API}/vehicles/`)
      .then(r => setVehicles(r.data.results || r.data))
      .catch(e => setError("Could not load vehicles"))
  }, [])

  if (error) return (
    <div style={{ width: 280, padding: 16, color: "#ef4444", fontSize: 13 }}>{error}</div>
  )

  return (
    <div style={{ width: 280, borderRight: "1px solid #e5e7eb", height: "100vh", overflowY: "auto", padding: 16, flexShrink: 0 }}>
      <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16, color: "#111" }}>Fleet Vehicles</h2>
      {vehicles.length === 0 && (
        <div style={{ fontSize: 13, color: "#9ca3af" }}>Loading vehicles...</div>
      )}
      {vehicles.map(v => (
        <div
          key={v.id}
          onClick={() => onSelect(v)}
          style={{
            padding: "12px",
            marginBottom: 8,
            borderRadius: 8,
            cursor: "pointer",
            background: selected?.id === v.id ? "#eff6ff" : "#f9fafb",
            border: selected?.id === v.id ? "1px solid #3b82f6" : "1px solid #e5e7eb",
          }}
        >
          <div style={{ fontWeight: 500, fontSize: 14, color: "#111" }}>{v.model} {v.year}</div>
          <div style={{ fontSize: 12, color: "#6b7280", marginTop: 2 }}>{v.vin}</div>
          <div style={{ display: "flex", gap: 12, marginTop: 6 }}>
            <span style={{ fontSize: 11, color: "#6b7280" }}>{v.event_count} events</span>
            {v.anomaly_count > 0 && (
              <span style={{ fontSize: 11, color: "#ef4444", fontWeight: 500 }}>
                {v.anomaly_count} critical
              </span>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}

function HeatmapChart({ vehicleId }) {
  const [data, setData] = useState([])

  useEffect(() => {
    if (!vehicleId) return
    axios.get(`${API}/vehicles/${vehicleId}/heatmap/`).then(r => setData(r.data))
  }, [vehicleId])

  return (
    <div style={{ background: "#fff", border: "1px solid #e5e7eb", borderRadius: 8, padding: 16, marginBottom: 24 }}>
      <div style={{ fontSize: 14, fontWeight: 500, marginBottom: 16, color: "#111" }}>
        Event severity by hour of day
      </div>
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={data} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
          <XAxis dataKey="label" tick={{ fontSize: 10 }} interval={2} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip />
          <Legend />
          <Bar dataKey="critical" fill="#ef4444" stackId="a" />
          <Bar dataKey="high" fill="#f97316" stackId="a" />
          <Bar dataKey="normal" fill="#e5e7eb" stackId="a" />
          <Bar dataKey="low" fill="#22c55e" stackId="a" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

function InvestigationView({ vehicle }) {
  const [events, setEvents] = useState([])
  const [summary, setSummary] = useState(null)
  const [start, setStart] = useState("")
  const [end, setEnd] = useState("")
  const [wsStatus, setWsStatus] = useState("disconnected")

  useEffect(() => {
    if (!vehicle) return
    fetchEvents()
    axios.get(`${API}/vehicles/${vehicle.id}/summary/`).then(r => setSummary(r.data))
  }, [vehicle])

  useEffect(() => {
    if (!vehicle) return

    const ws = new WebSocket(`${WS_BASE}/${vehicle.id}/events/`)

    ws.onopen = () => {
      setWsStatus("connected")
      console.log("WebSocket connected")
    }

    ws.onmessage = (e) => {
      const newEvent = JSON.parse(e.data)
      setEvents(prev => [newEvent, ...prev])
      if (newEvent.severity === "critical") {
        setSummary(prev => prev ? { ...prev, anomaly_count: prev.anomaly_count + 1 } : prev)
      }
    }

    ws.onerror = (e) => {
      setWsStatus("error")
      console.error("WebSocket error", e)
    }

    ws.onclose = () => {
      setWsStatus("disconnected")
    }

    return () => ws.close()
  }, [vehicle])

  function fetchEvents() {
    let url = `${API}/vehicles/${vehicle.id}/events/?`
    if (start) url += `start=${start}&`
    if (end) url += `end=${end}`
    axios.get(url).then(r => setEvents(r.data))
  }

  function exportCSV() {
    window.open(`${API}/vehicles/${vehicle.id}/export/`)
  }

  if (!vehicle) return (
    <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", color: "#9ca3af" }}>
      Select a vehicle to investigate
    </div>
  )

  const chartData = [...events].reverse().map(e => ({
    time: new Date(e.timestamp).toLocaleTimeString(),
    speed: e.speed,
    severity: e.severity,
    event_type: e.event_type,
  }))

  const criticalTimes = chartData
    .map((d, i) => ({ ...d, index: i }))
    .filter(d => d.severity === "critical")

  return (
    <div style={{ flex: 1, padding: 24, overflowY: "auto" }}>

      {/* WS status badge */}
      <div style={{ display: "flex", justifyContent: "flex-end", marginBottom: 12 }}>
        <span style={{
          fontSize: 11, padding: "2px 10px", borderRadius: 99, fontWeight: 500,
          background: wsStatus === "connected" ? "#dcfce7" : "#f3f4f6",
          color: wsStatus === "connected" ? "#15803d" : "#6b7280"
        }}>
          {wsStatus === "connected" ? "Live" : "Offline"}
        </span>
      </div>

      {summary && (
        <div style={{ display: "flex", gap: 16, marginBottom: 24, flexWrap: "wrap" }}>
          {[
            { label: "Vehicle", value: `${vehicle.model} ${vehicle.year}` },
            { label: "VIN", value: vehicle.vin },
            { label: "Total events", value: summary.total_events },
            { label: "Max speed", value: `${Math.round(summary.max_speed)} mph` },
            { label: "Critical events", value: summary.anomaly_count, alert: summary.anomaly_count > 0 },
          ].map(card => (
            <div key={card.label} style={{
              background: card.alert ? "#fef2f2" : "#f9fafb",
              border: `1px solid ${card.alert ? "#fca5a5" : "#e5e7eb"}`,
              borderRadius: 8, padding: "12px 16px", minWidth: 120
            }}>
              <div style={{ fontSize: 11, color: "#6b7280", marginBottom: 4 }}>{card.label}</div>
              <div style={{ fontSize: 16, fontWeight: 600, color: card.alert ? "#ef4444" : "#111" }}>{card.value}</div>
            </div>
          ))}
        </div>
      )}

      <div style={{ display: "flex", gap: 12, marginBottom: 24, alignItems: "flex-end", flexWrap: "wrap" }}>
        <div>
          <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 4 }}>Start time</div>
          <input type="datetime-local" value={start} onChange={e => setStart(e.target.value)}
            style={{ padding: "6px 10px", border: "1px solid #e5e7eb", borderRadius: 6, fontSize: 13 }} />
        </div>
        <div>
          <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 4 }}>End time</div>
          <input type="datetime-local" value={end} onChange={e => setEnd(e.target.value)}
            style={{ padding: "6px 10px", border: "1px solid #e5e7eb", borderRadius: 6, fontSize: 13 }} />
        </div>
        <button onClick={fetchEvents} style={{
          padding: "7px 16px", background: "#3b82f6", color: "#fff",
          border: "none", borderRadius: 6, cursor: "pointer", fontSize: 13
        }}>Filter</button>
        <button onClick={exportCSV} style={{
          padding: "7px 16px", background: "#fff", color: "#374151",
          border: "1px solid #e5e7eb", borderRadius: 6, cursor: "pointer", fontSize: 13
        }}>Export CSV</button>
      </div>

      <div style={{ background: "#fff", border: "1px solid #e5e7eb", borderRadius: 8, padding: 16, marginBottom: 24 }}>
        <div style={{ fontSize: 14, fontWeight: 500, marginBottom: 16, color: "#111" }}>
          Speed over time — red markers indicate critical events
        </div>
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
            <XAxis dataKey="time" tick={{ fontSize: 11 }} interval="preserveStartEnd" />
            <YAxis tick={{ fontSize: 11 }} unit=" mph" />
            <Tooltip formatter={(v) => [`${v} mph`, "Speed"]} />
            {criticalTimes.map((d, i) => (
              <ReferenceLine key={i} x={d.time} stroke="#ef4444" strokeDasharray="3 3" strokeWidth={1.5} />
            ))}
            <Line type="monotone" dataKey="speed" stroke="#3b82f6" dot={false} strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <HeatmapChart vehicleId={vehicle.id} />

      <div style={{ background: "#fff", border: "1px solid #e5e7eb", borderRadius: 8, overflow: "hidden" }}>
        <div style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", fontSize: 14, fontWeight: 500, color: "#111", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span>Event log ({events.length} events)</span>
          {wsStatus === "connected" && (
            <span style={{ fontSize: 11, color: "#15803d" }}>Receiving live events</span>
          )}
        </div>
        <div style={{ maxHeight: 320, overflowY: "auto" }}>
          {events.map((e, idx) => (
            <div key={e.id || idx} style={{
              display: "flex", gap: 16, padding: "10px 16px",
              borderBottom: "1px solid #f3f4f6", alignItems: "center",
              background: e.severity === "critical" ? "#fef2f2" : "#fff"
            }}>
              <span style={{
                fontSize: 11, fontWeight: 500, padding: "2px 8px", borderRadius: 99,
                background: e.severity === "critical" ? "#fee2e2" : "#f3f4f6",
                color: severityColor[e.severity]
              }}>{e.severity}</span>
              <span style={{ fontSize: 13, color: "#374151", minWidth: 160 }}>
                {e.event_type.replace(/_/g, " ")}
              </span>
              <span style={{ fontSize: 13, color: "#6b7280" }}>{e.speed} mph</span>
              <span style={{ fontSize: 12, color: "#9ca3af", marginLeft: "auto" }}>
                {new Date(e.timestamp).toLocaleString()}
              </span>
              {e.description && (
                <span style={{ fontSize: 12, color: "#6b7280" }}>{e.description}</span>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default function App() {
  const [selected, setSelected] = useState(null)

  return (
    <div style={{ display: "flex", fontFamily: "system-ui, sans-serif", minHeight: "100vh", background: "#fff" }}>
      <VehicleList onSelect={setSelected} selected={selected} />
      <InvestigationView vehicle={selected} />
    </div>
  )
}