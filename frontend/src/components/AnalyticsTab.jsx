import { useState, useEffect } from 'react'

export default function AnalyticsTab() {
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [filterPlatform, setFilterPlatform] = useState('')

  const fetchAnalytics = async () => {
    setLoading(true)
    setError('')
    try {
      const params = filterPlatform ? `?platform=${filterPlatform}` : ''
      const res = await fetch(`/api/analytics/summary${params}`)
      if (!res.ok) throw new Error('Failed to load analytics')
      setAnalytics(await res.json())
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchAnalytics() }, [filterPlatform])

  const stats = analytics ? [
    { label: 'Total Posts', value: analytics.total_posts },
    { label: 'Impressions', value: analytics.total_impressions },
    { label: 'Likes', value: analytics.total_likes },
    { label: 'Reposts', value: analytics.total_reposts },
    { label: 'Comments', value: analytics.total_comments },
    { label: 'Clicks', value: analytics.total_clicks },
  ] : []

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <h2>Analytics</h2>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <select
            value={filterPlatform}
            onChange={e => setFilterPlatform(e.target.value)}
            style={{ width: 'auto', minWidth: 140 }}
          >
            <option value="">All Platforms</option>
            <option value="twitter">Twitter</option>
            <option value="linkedin">LinkedIn</option>
          </select>
          <button className="btn btn-sm btn-secondary" onClick={fetchAnalytics}>
            Refresh
          </button>
        </div>
      </div>

      {error && <div className="error-toast">{error}</div>}

      {loading ? (
        <div className="loading"><span className="spinner" /> Loading analytics...</div>
      ) : !analytics || analytics.total_posts === 0 ? (
        <div className="empty-state">
          <h3>No analytics data yet</h3>
          <p>Publish posts to start tracking engagement metrics.</p>
        </div>
      ) : (
        <>
          <div className="stats-grid">
            {stats.map(s => (
              <div key={s.label} className="stat-card">
                <div className="stat-value">{s.value.toLocaleString()}</div>
                <div className="stat-label">{s.label}</div>
              </div>
            ))}
          </div>

          {analytics.platform_breakdown && Object.keys(analytics.platform_breakdown).length > 0 && (
            <div style={{ marginTop: 20 }}>
              <h3>Platform Breakdown</h3>
              <div className="stats-grid" style={{ marginTop: 12 }}>
                {Object.entries(analytics.platform_breakdown).map(([platform, data]) => (
                  <div key={platform} className="stat-card">
                    <div className={`platform-${platform}`} style={{ fontWeight: 600, marginBottom: 8 }}>
                      {platform.toUpperCase()}
                    </div>
                    <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
                      <div>{data.count} posts</div>
                      <div>{data.impressions?.toLocaleString()} impressions</div>
                      <div>{data.likes?.toLocaleString()} likes</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
