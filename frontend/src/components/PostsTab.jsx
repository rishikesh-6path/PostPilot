import { useState, useEffect, useCallback } from 'react'

export default function PostsTab() {
  const [posts, setPosts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [filterPlatform, setFilterPlatform] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const [scheduleId, setScheduleId] = useState(null)
  const [scheduleDate, setScheduleDate] = useState('')

  const fetchPosts = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = new URLSearchParams()
      if (filterPlatform) params.set('platform', filterPlatform)
      if (filterStatus) params.set('status', filterStatus)
      const res = await fetch(`/api/posts?${params}`)
      if (!res.ok) throw new Error('Failed to load posts')
      setPosts(await res.json())
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [filterPlatform, filterStatus])

  useEffect(() => { fetchPosts() }, [fetchPosts])

  const publishPost = async (id) => {
    try {
      const res = await fetch('/api/posts/publish', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ post_id: id }),
      })
      if (!res.ok) throw new Error('Publish failed')
      fetchPosts()
    } catch (e) {
      setError(e.message)
    }
  }

  const deletePost = async (id) => {
    try {
      const res = await fetch(`/api/posts/${id}`, { method: 'DELETE' })
      if (!res.ok) throw new Error('Delete failed')
      fetchPosts()
    } catch (e) {
      setError(e.message)
    }
  }

  const schedulePost = async () => {
    if (!scheduleId || !scheduleDate) return
    try {
      const res = await fetch('/api/posts/schedule', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ post_id: scheduleId, scheduled_at: scheduleDate }),
      })
      if (!res.ok) throw new Error('Schedule failed')
      setScheduleId(null)
      setScheduleDate('')
      fetchPosts()
    } catch (e) {
      setError(e.message)
    }
  }

  const badgeClass = (status) => `badge badge-${status}`

  return (
    <div className="card">
      <h2>Posts</h2>

      <div className="filter-bar">
        <select value={filterPlatform} onChange={e => setFilterPlatform(e.target.value)}>
          <option value="">All Platforms</option>
          <option value="twitter">Twitter</option>
          <option value="linkedin">LinkedIn</option>
          <option value="both">Both</option>
        </select>
        <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="draft">Draft</option>
          <option value="scheduled">Scheduled</option>
          <option value="published">Published</option>
          <option value="failed">Failed</option>
        </select>
        <button className="btn btn-sm btn-secondary" onClick={fetchPosts}>Refresh</button>
      </div>

      {error && <div className="error-toast">{error}</div>}

      {loading ? (
        <div className="loading"><span className="spinner" /> Loading posts...</div>
      ) : posts.length === 0 ? (
        <div className="empty-state">
          <h3>No posts yet</h3>
          <p>Generate content and save it as a draft to see it here.</p>
        </div>
      ) : (
        posts.map(post => (
          <div key={post.id} className="post-item">
            <div className="post-item-header">
              <div className="post-item-meta">
                <span className={`platform-${post.platform}`}>
                  {post.platform.toUpperCase()}
                </span>
                <span className={badgeClass(post.status)}>{post.status}</span>
                {post.topic && <span>Topic: {post.topic}</span>}
              </div>
              <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                {new Date(post.created_at).toLocaleDateString()}
              </span>
            </div>

            <div className="post-item-content">{post.content}</div>

            {post.linkedin_content && (
              <div className="post-item-content" style={{ borderTop: '1px solid var(--border)', paddingTop: 8, marginTop: 8 }}>
                <span style={{ fontSize: 11, color: 'var(--text-secondary)' }}>LinkedIn:</span><br />
                {post.linkedin_content}
              </div>
            )}

            {post.error_message && (
              <div className="error-toast" style={{ marginBottom: 8 }}>{post.error_message}</div>
            )}

            <div className="post-item-actions">
              {post.status === 'draft' && (
                <>
                  <button className="btn btn-sm btn-success" onClick={() => publishPost(post.id)}>
                    Publish Now
                  </button>
                  {scheduleId === post.id ? (
                    <>
                      <input
                        type="datetime-local"
                        value={scheduleDate}
                        onChange={e => setScheduleDate(e.target.value)}
                        style={{ width: 'auto' }}
                      />
                      <button className="btn btn-sm btn-primary" onClick={schedulePost}>
                        Confirm
                      </button>
                      <button className="btn btn-sm btn-secondary" onClick={() => setScheduleId(null)}>
                        Cancel
                      </button>
                    </>
                  ) : (
                    <button className="btn btn-sm btn-secondary" onClick={() => setScheduleId(post.id)}>
                      Schedule
                    </button>
                  )}
                </>
              )}
              {(post.status === 'draft' || post.status === 'failed') && (
                <button className="btn btn-sm btn-danger" onClick={() => deletePost(post.id)}>
                  Delete
                </button>
              )}
            </div>
          </div>
        ))
      )}
    </div>
  )
}
