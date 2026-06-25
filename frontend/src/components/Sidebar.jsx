import { useStore } from '@/store/chatStore'
import { getChatHistory } from '@/api/client'
import { useEffect } from 'react'
import { formatDistanceToNow } from 'date-fns'

export default function Sidebar() {
  const {
    sidebarOpen, isAuthenticated, user, sessions,
    setSessions, activeSessionId, setActiveSession,
    clearMessages, openAuthModal, clearAuth
  } = useStore()

  useEffect(() => {
    if (isAuthenticated) {
      getChatHistory()
        .then(r => setSessions(r.data.sessions))
        .catch(console.error)
    }
  }, [isAuthenticated])

  const handleNewChat = () => {
    clearMessages()
    setActiveSession(null)
  }

  return (
    <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
      {/* Logo */}
      <div className="sidebar-logo">
        <div className="sidebar-logo-icon">🌍</div>
        <div className="sidebar-logo-text">
          <h1>ClimateAI</h1>
          <span>SDG 13 · NDMA · NAPCC</span>
        </div>
      </div>

      {/* New Chat */}
      <div className="sidebar-section">
        <button className="new-chat-btn" onClick={handleNewChat} id="new-chat-btn">
          <span>✨</span> New Conversation
        </button>
      </div>

      {/* Chat History */}
      <div className="sidebar-history">
        <div className="sidebar-section-title">Chat History</div>

        {!isAuthenticated && (
          <div style={{ padding: '12px', background: 'var(--bg-glass)', borderRadius: 'var(--radius-md)', fontSize: 12, color: 'var(--text-muted)', lineHeight: 1.5 }}>
            <div style={{ marginBottom: 8 }}>🔒 Sign in to save your conversations and access them later.</div>
            <button
              onClick={() => openAuthModal('register')}
              style={{ background: 'var(--accent-green-dim)', border: '1px solid var(--border-accent)', borderRadius: 'var(--radius-md)', color: 'var(--accent-green)', padding: '6px 12px', fontSize: 12, fontWeight: 600, cursor: 'pointer', width: '100%' }}
            >
              Create Free Account
            </button>
          </div>
        )}

        {isAuthenticated && sessions.length === 0 && (
          <div style={{ fontSize: 12, color: 'var(--text-muted)', padding: '12px 4px' }}>
            No saved conversations yet. Start chatting!
          </div>
        )}

        {sessions.map(session => (
          <div
            key={session.session_id}
            className={`history-item ${activeSessionId === session.session_id ? 'active' : ''}`}
            onClick={() => setActiveSession(session.session_id)}
            id={`session-${session.session_id}`}
          >
            <div className="history-item-city">📍 {session.city}</div>
            <div className="history-item-msg">{session.last_message || 'No messages'}</div>
            <div className="history-item-time">
              {session.created_at
                ? formatDistanceToNow(new Date(session.created_at), { addSuffix: true })
                : ''}
            </div>
          </div>
        ))}
      </div>

      {/* Footer */}
      <div className="sidebar-footer">
        {isAuthenticated ? (
          <div style={{ marginBottom: 12 }}>
            <div style={{ fontSize: 13, color: 'var(--text-primary)', fontWeight: 600, marginBottom: 2 }}>
              👤 {user?.username}
            </div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 8 }}>{user?.email}</div>
            <button
              onClick={clearAuth}
              style={{ background: 'transparent', border: '1px solid var(--border)', borderRadius: 'var(--radius-md)', color: 'var(--text-muted)', padding: '5px 12px', fontSize: 12, cursor: 'pointer', width: '100%' }}
            >
              Sign Out
            </button>
          </div>
        ) : null}

        <div className="sdg-badge">
          <span className="sdg-badge-icon">🎯</span>
          <div>
            <div style={{ color: 'var(--text-secondary)', fontSize: 11, fontWeight: 600 }}>UN SDG 13</div>
            <div style={{ fontSize: 10 }}>Climate Action</div>
          </div>
        </div>
      </div>
    </aside>
  )
}
