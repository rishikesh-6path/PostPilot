import './styles/App.css'
import Dashboard from './components/Dashboard'

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <div>
          <h1>PostPilot</h1>
          <span className="subtitle">Social Media Manager</span>
        </div>
      </header>
      <Dashboard />
    </div>
  )
}

export default App
