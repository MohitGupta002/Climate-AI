import axios from 'axios'

// Base Axios instance — proxied to FastAPI via Vite
export const apiClient = axios.create({
  baseURL: '/api',
  timeout: 60000,  // 60s for LLM responses
  headers: { 'Content-Type': 'application/json' },
})

// ── Request interceptor — attach auth token ───────────────────────────────
apiClient.interceptors.request.use((config) => {
  const stored = localStorage.getItem('climate-ai-store')
  if (stored) {
    try {
      const { state } = JSON.parse(stored)
      if (state?.token) {
        config.headers['Authorization'] = `Bearer ${state.token}`
      }
    } catch (_) {}
  }
  return config
})

// ── Response interceptor — handle 401 ────────────────────────────────────
apiClient.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      // Token expired — clear auth silently
      localStorage.removeItem('climate-ai-store')
    }
    return Promise.reject(err)
  }
)

// ── API functions ─────────────────────────────────────────────────────────

/** Send a chat message */
export const sendChat = (message, city, sessionId, language) =>
  apiClient.post('/chat', { message, city, session_id: sessionId, language })

/** Get user's chat session history */
export const getChatHistory = () =>
  apiClient.get('/chat/history')

/** Get all messages for a specific session */
export const getSessionMessages = (sessionId) =>
  apiClient.get(`/chat/session/${sessionId}`)

/** Get weather data */
export const getWeather = (city) =>
  apiClient.get('/weather', { params: { city } })

/** Get AQI data */
export const getAQI = (city) =>
  apiClient.get('/aqi', { params: { city } })

/** Get flood risk data */
export const getFlood = (city) =>
  apiClient.get('/flood', { params: { city } })

/** Get unified environmental data and risk scores for a city */
export const getEnvironmentalData = (city) =>
  apiClient.get('/environmental-data', { params: { city } })

/** Register a new user */
export const register = (email, username, password, preferred_language) =>
  apiClient.post('/auth/register', { email, username, password, preferred_language })

/** Login */
export const login = (email, password) =>
  apiClient.post('/auth/login', { email, password })

/** Get current user profile */
export const getMe = () =>
  apiClient.get('/auth/me')
