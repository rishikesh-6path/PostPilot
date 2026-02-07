import { useState } from 'react'

export default function CalendarTab() {
  const [niche, setNiche] = useState('')
  const [days, setDays] = useState(7)
  const [calendar, setCalendar] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [saveMsg, setSaveMsg] = useState('')

  const generateCalendar = async () => {
    setLoading(true)
    setError('')
    setCalendar(null)
    setSaveMsg('')
    try {
      const res = await fetch('/api/calendar/suggest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ niche, days }),
      })
      if (!res.ok) throw new Error(await res.text())
      setCalendar(await res.json())
    } catch (e) {
      setError(e.message || 'Calendar generation failed')
    } finally {
      setLoading(false)
    }
  }

  const saveAllDrafts = async () => {
    if (!calendar) return
    setSaveMsg('')
    setError('')
    let saved = 0
    try {
      for (const day of calendar.days) {
        const res = await fetch('/api/posts/save', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            platform: day.platform,
            content: day.content_idea || day.topic,
            topic: day.topic,
          }),
        })
        if (res.ok) saved++
      }
      setSaveMsg(`Saved ${saved} drafts!`)
    } catch (e) {
      setError(e.message || 'Save failed')
    }
  }

  return (
    <div className="card">
      <h2>Content Calendar</h2>

      <div className="form-row">
        <div className="form-group">
          <label>Niche / Industry</label>
          <input
            type="text"
            value={niche}
            onChange={e => setNiche(e.target.value)}
            placeholder="e.g., SaaS, Healthcare, Fintech"
          />
        </div>
        <div className="form-group">
          <label>Days</label>
          <select value={days} onChange={e => setDays(Number(e.target.value))}>
            {[3, 5, 7, 14, 30].map(n => (
              <option key={n} value={n}>{n} days</option>
            ))}
          </select>
        </div>
      </div>

      <button
        className="btn btn-primary"
        onClick={generateCalendar}
        disabled={!niche.trim() || loading}
      >
        {loading && <span className="spinner" />}
        {loading ? 'Generating...' : 'Generate Calendar'}
      </button>

      {error && <div className="error-toast" style={{ marginTop: 12 }}>{error}</div>}

      {calendar && (
        <div style={{ marginTop: 16 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <h3>Calendar for &quot;{calendar.niche}&quot;</h3>
            <button className="btn btn-sm btn-success" onClick={saveAllDrafts}>
              Save All as Drafts
            </button>
          </div>
          {saveMsg && <div style={{ color: 'var(--success)', marginBottom: 12, fontSize: 14 }}>{saveMsg}</div>}

          <div className="calendar-grid">
            {calendar.days.map((day, i) => (
              <div key={i} className="calendar-day">
                <div className="day-label">{day.date}</div>
                <div className="day-topic">{day.topic}</div>
                <div className="day-platform">
                  <span className={`platform-${day.platform}`}>{day.platform}</span>
                </div>
                {day.content_idea && (
                  <div className="day-idea">{day.content_idea}</div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
