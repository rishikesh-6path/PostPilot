import { useState } from 'react'

export default function GenerateTab() {
  const [topic, setTopic] = useState('')
  const [platform, setPlatform] = useState('twitter')
  const [tone, setTone] = useState('professional')
  const [mode, setMode] = useState('single') // single | thread
  const [numTweets, setNumTweets] = useState(5)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [saveMsg, setSaveMsg] = useState('')

  const generate = async () => {
    setLoading(true)
    setError('')
    setResult(null)
    setSaveMsg('')

    try {
      if (mode === 'thread') {
        const res = await fetch('/api/generate/thread', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ topic, num_tweets: numTweets, tone }),
        })
        if (!res.ok) throw new Error(await res.text())
        const data = await res.json()
        setResult({ type: 'thread', data })
      } else {
        const res = await fetch('/api/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ topic, platform, tone }),
        })
        if (!res.ok) throw new Error(await res.text())
        const data = await res.json()
        setResult({ type: 'single', data })
      }
    } catch (e) {
      setError(e.message || 'Generation failed')
    } finally {
      setLoading(false)
    }
  }

  const saveDraft = async () => {
    if (!result) return
    setSaveMsg('')
    try {
      const body = result.type === 'thread'
        ? {
            platform: 'twitter',
            content: JSON.stringify(result.data.tweets),
            topic,
          }
        : {
            platform: result.data.platform,
            content: result.data.content,
            linkedin_content: result.data.linkedin_content || null,
            topic: result.data.topic,
            hashtags: result.data.hashtags,
          }

      const res = await fetch('/api/posts/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })
      if (!res.ok) throw new Error(await res.text())
      setSaveMsg('Saved as draft!')
    } catch (e) {
      setError(e.message || 'Save failed')
    }
  }

  return (
    <div className="card">
      <h2>Generate Content</h2>

      <div className="form-group">
        <label>Mode</label>
        <div className="btn-group" style={{ marginTop: 0 }}>
          <button
            className={`btn btn-sm ${mode === 'single' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setMode('single')}
          >
            Single Post
          </button>
          <button
            className={`btn btn-sm ${mode === 'thread' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setMode('thread')}
          >
            Thread
          </button>
        </div>
      </div>

      <div className="form-group">
        <label>Topic</label>
        <input
          type="text"
          value={topic}
          onChange={e => setTopic(e.target.value)}
          placeholder="e.g., Benefits of AI in healthcare"
        />
      </div>

      <div className="form-row">
        {mode === 'single' && (
          <div className="form-group">
            <label>Platform</label>
            <select value={platform} onChange={e => setPlatform(e.target.value)}>
              <option value="twitter">Twitter / X</option>
              <option value="linkedin">LinkedIn</option>
              <option value="both">Both</option>
            </select>
          </div>
        )}
        <div className="form-group">
          <label>Tone</label>
          <select value={tone} onChange={e => setTone(e.target.value)}>
            <option value="professional">Professional</option>
            <option value="casual">Casual</option>
            <option value="humorous">Humorous</option>
            <option value="informative">Informative</option>
            <option value="inspirational">Inspirational</option>
          </select>
        </div>
        {mode === 'thread' && (
          <div className="form-group">
            <label>Tweets</label>
            <select value={numTweets} onChange={e => setNumTweets(Number(e.target.value))}>
              {[3, 5, 7, 10].map(n => (
                <option key={n} value={n}>{n} tweets</option>
              ))}
            </select>
          </div>
        )}
      </div>

      <button
        className="btn btn-primary"
        onClick={generate}
        disabled={!topic.trim() || loading}
      >
        {loading && <span className="spinner" />}
        {loading ? 'Generating...' : 'Generate'}
      </button>

      {error && <div className="error-toast" style={{ marginTop: 12 }}>{error}</div>}

      {result && result.type === 'single' && (
        <div style={{ marginTop: 16 }}>
          <h3>Twitter / X</h3>
          <div className="content-preview">
            {result.data.content}
            {result.data.hashtags?.length > 0 && (
              <div className="hashtags">{result.data.hashtags.join(' ')}</div>
            )}
          </div>

          {result.data.linkedin_content && (
            <>
              <h3>LinkedIn</h3>
              <div className="content-preview">
                {result.data.linkedin_content}
              </div>
            </>
          )}

          <div className="btn-group">
            <button className="btn btn-success" onClick={saveDraft}>
              Save as Draft
            </button>
          </div>
          {saveMsg && <div style={{ color: 'var(--success)', marginTop: 8, fontSize: 14 }}>{saveMsg}</div>}
        </div>
      )}

      {result && result.type === 'thread' && (
        <div style={{ marginTop: 16 }}>
          <h3>Thread ({result.data.num_tweets} tweets)</h3>
          <ul className="thread-list">
            {result.data.tweets.map((tweet, i) => (
              <li key={i} className="thread-item">{tweet}</li>
            ))}
          </ul>
          <div className="btn-group">
            <button className="btn btn-success" onClick={saveDraft}>
              Save as Draft
            </button>
          </div>
          {saveMsg && <div style={{ color: 'var(--success)', marginTop: 8, fontSize: 14 }}>{saveMsg}</div>}
        </div>
      )}
    </div>
  )
}
