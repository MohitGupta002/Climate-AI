import { useStore } from '@/store/chatStore'
import { Menu, MapPin, Globe } from 'lucide-react'

const CITIES = [
  'Delhi', 'Mumbai', 'Bangalore', 'Hyderabad', 'Chennai',
  'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow',
  'Bhopal', 'Patna', 'Bhubaneswar', 'Guwahati', 'Chandigarh',
  'Srinagar', 'Shimla', 'Dehradun', 'Nagpur', 'Surat', 'Varanasi', 'Indore',
]

export default function Header() {
  const {
    toggleSidebar, city, setCity,
    language, setLanguage,
    isAuthenticated, openAuthModal, user,
  } = useStore()

  return (
    <header className="header">
      <div className="header-left">
        <button
          onClick={toggleSidebar}
          style={{ background: 'transparent', border: 'none', color: 'var(--text-secondary)', cursor: 'pointer', padding: 4, display: 'flex', alignItems: 'center' }}
          id="sidebar-toggle-btn"
          aria-label="Toggle sidebar"
        >
          <Menu size={20} />
        </button>

        <div className="city-selector" id="city-selector">
          <MapPin size={14} color="var(--accent-green)" />
          <select
            className="city-select"
            value={city}
            onChange={(e) => setCity(e.target.value)}
            id="city-dropdown"
          >
            {CITIES.map(c => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 13, color: 'var(--text-muted)' }}>
          <Globe size={13} />
          <span>India</span>
        </div>
      </div>

      <div className="header-right">
        {/* Language Toggle */}
        <div className="lang-toggle" id="lang-toggle">
          {[['auto', '🌐'], ['en', 'EN'], ['hi', 'हि']].map(([code, label]) => (
            <button
              key={code}
              className={`lang-btn ${language === code ? 'active' : ''}`}
              onClick={() => setLanguage(code)}
              id={`lang-btn-${code}`}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Auth buttons */}
        {isAuthenticated ? (
          <div style={{ fontSize: 13, color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: 6 }}>
            <span style={{ color: 'var(--accent-green)', fontWeight: 600 }}>👤</span>
            <span>{user?.username}</span>
          </div>
        ) : (
          <>
            <button className="auth-btn" onClick={() => openAuthModal('login')} id="login-btn">
              Sign In
            </button>
            <button className="auth-btn primary" onClick={() => openAuthModal('register')} id="register-btn">
              Sign Up
            </button>
          </>
        )}
      </div>
    </header>
  )
}
