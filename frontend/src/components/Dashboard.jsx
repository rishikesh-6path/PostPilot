import { useState } from 'react'
import GenerateTab from './GenerateTab'
import PostsTab from './PostsTab'
import CalendarTab from './CalendarTab'
import AnalyticsTab from './AnalyticsTab'

const TABS = [
  { id: 'generate', label: 'Generate' },
  { id: 'posts', label: 'Posts' },
  { id: 'calendar', label: 'Calendar' },
  { id: 'analytics', label: 'Analytics' },
]

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('generate')

  return (
    <div>
      <nav className="tab-nav">
        {TABS.map(tab => (
          <button
            key={tab.id}
            className={`tab-btn ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </nav>
      <div>
        {activeTab === 'generate' && <GenerateTab />}
        {activeTab === 'posts' && <PostsTab />}
        {activeTab === 'calendar' && <CalendarTab />}
        {activeTab === 'analytics' && <AnalyticsTab />}
      </div>
    </div>
  )
}
