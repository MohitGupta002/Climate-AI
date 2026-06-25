import { useState } from 'react'
import { X } from 'lucide-react'
import toast from 'react-hot-toast'
import { useStore } from '@/store/chatStore'
import { login as apiLogin, register as apiRegister } from '@/api/client'

export default function AuthModal() {
  const { authMode, closeAuthModal, setAuth } = useStore()
  const [mode, setMode] = useState(authMode)
  const [loading, setLoading] = useState(false)
  const [form, setForm] = useState({
    email: '', username: '', password: '', confirm: '', language: 'auto'
  })

  const update = (k) => (e) => setForm(f => ({ ...f, [k]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)

    try {
      if (mode === 'register') {
        if (form.password !== form.confirm) {
          toast.error('Passwords do not match')
          return
        }
        const res = await apiRegister(form.email, form.username, form.password, form.language)
        setAuth(res.data.user, res.data.access_token)
        toast.success(`Welcome, ${res.data.user.username}! 🌍`)
      } else {
        const res = await apiLogin(form.email, form.password)
        setAuth(res.data.user, res.data.access_token)
        toast.success(`Welcome back, ${res.data.user.username}!`)
      }
      closeAuthModal()
    } catch (err) {
      const msg = err.response?.data?.detail || 'Something went wrong. Please try again.'
      toast.error(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="modal-overlay" onClick={closeAuthModal} id="auth-modal-overlay">
      <div className="modal" onClick={e => e.stopPropagation()} id="auth-modal">
        <button className="modal-close" onClick={closeAuthModal} id="modal-close-btn">
          <X size={16} />
        </button>

        <div className="modal-title">
          {mode === 'login' ? '👋 Welcome back' : '🌍 Join ClimateAI'}
        </div>
        <div className="modal-subtitle">
          {mode === 'login'
            ? 'Sign in to access your saved climate conversations.'
            : 'Create an account to save chats and get personalized climate insights.'
          }
        </div>

        <form onSubmit={handleSubmit}>
          {mode === 'register' && (
            <div className="form-field">
              <label className="form-label" htmlFor="reg-username">Username</label>
              <input
                id="reg-username"
                className="form-input"
                type="text"
                placeholder="your_username"
                value={form.username}
                onChange={update('username')}
                required
                minLength={3}
              />
            </div>
          )}

          <div className="form-field">
            <label className="form-label" htmlFor="auth-email">Email</label>
            <input
              id="auth-email"
              className="form-input"
              type="email"
              placeholder="you@example.com"
              value={form.email}
              onChange={update('email')}
              required
            />
          </div>

          <div className="form-field">
            <label className="form-label" htmlFor="auth-password">Password</label>
            <input
              id="auth-password"
              className="form-input"
              type="password"
              placeholder={mode === 'register' ? 'Min. 8 characters' : 'Your password'}
              value={form.password}
              onChange={update('password')}
              required
              minLength={mode === 'register' ? 8 : 1}
            />
          </div>

          {mode === 'register' && (
            <>
              <div className="form-field">
                <label className="form-label" htmlFor="auth-confirm">Confirm Password</label>
                <input
                  id="auth-confirm"
                  className="form-input"
                  type="password"
                  placeholder="Repeat password"
                  value={form.confirm}
                  onChange={update('confirm')}
                  required
                />
              </div>

              <div className="form-field">
                <label className="form-label" htmlFor="auth-language">Preferred Language</label>
                <select
                  id="auth-language"
                  className="form-input"
                  value={form.language}
                  onChange={update('language')}
                  style={{ cursor: 'pointer' }}
                >
                  <option value="auto">🌐 Auto-detect</option>
                  <option value="en">🇬🇧 English</option>
                  <option value="hi">🇮🇳 हिंदी (Hindi)</option>
                </select>
              </div>
            </>
          )}

          <button
            type="submit"
            className="modal-submit-btn"
            id="auth-submit-btn"
            disabled={loading}
          >
            {loading
              ? '⏳ Please wait...'
              : mode === 'login' ? 'Sign In' : 'Create Account'
            }
          </button>
        </form>

        <div className="modal-switch">
          {mode === 'login' ? (
            <>Don&apos;t have an account?{' '}
              <button onClick={() => setMode('register')} id="switch-to-register">Sign up</button>
            </>
          ) : (
            <>Already have an account?{' '}
              <button onClick={() => setMode('login')} id="switch-to-login">Sign in</button>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
