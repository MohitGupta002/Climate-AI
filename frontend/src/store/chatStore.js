import { create } from 'zustand'
import { persist, createJSONStorage } from 'zustand/middleware'
import { apiClient } from '@/api/client'

// ── Auth & Chat Store ──────────────────────────────────────────────────────

export const useStore = create(
  persist(
    (set, get) => ({
      // ── Auth State ───────────────────────────────────────────
      user: null,
      token: null,
      isAuthenticated: false,

      setAuth: (user, token) => {
        apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`
        set({ user, token, isAuthenticated: true })
      },

      clearAuth: () => {
        delete apiClient.defaults.headers.common['Authorization']
        set({ user: null, token: null, isAuthenticated: false, sessions: [], activeSessionId: null })
      },

      // ── Language ─────────────────────────────────────────────
      language: 'auto', // auto | en | hi
      setLanguage: (lang) => set({ language: lang }),

      // ── City ─────────────────────────────────────────────────
      city: 'Delhi',
      setCity: (city) => set({ city }),

      fetchEnvironmentalData: async (city) => {
        set({
          dashboardLoading: true,
          riskData: null,
          weatherData: null,
          aqiData: null,
        })
        try {
          const res = await apiClient.get('/environmental-data', { params: { city } })
          const data = res.data
          set({
            riskData: data.risk,
            weatherData: data.weather,
            aqiData: data.aqi,
            dashboardLoading: false,
          })
        } catch (err) {
          console.error('Failed to fetch environmental data:', err)
          set({ dashboardLoading: false })
        }
      },

      // ── Chat Sessions ─────────────────────────────────────────
      sessions: [],          // [{session_id, city, last_message, ...}] from API
      activeSessionId: null,

      setSessions: (sessions) => set({ sessions }),
      setActiveSession: (id) => set({ activeSessionId: id }),

      // ── Current Chat Messages ─────────────────────────────────
      messages: [],          // [{role: 'user'|'assistant', content, ...}]
      isLoading: false,
      dashboardLoading: false,
      riskData: null,        // latest risk report from backend
      weatherData: null,
      aqiData: null,

      addMessage: (msg) => set((state) => ({ messages: [...state.messages, msg] })),

      clearMessages: () => set({
        messages: [],
        riskData: null,
        weatherData: null,
        aqiData: null,
        activeSessionId: null,
      }),

      setLoading: (v) => set({ isLoading: v }),

      setEnvironmentalData: (risk, weather, aqi) => set({
        riskData: risk,
        weatherData: weather,
        aqiData: aqi,
      }),

      // ── UI State ──────────────────────────────────────────────
      sidebarOpen: false,
      authModalOpen: false,
      authMode: 'login',     // 'login' | 'register'

      toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
      openAuthModal: (mode = 'login') => set({ authModalOpen: true, authMode: mode }),
      closeAuthModal: () => set({ authModalOpen: false }),
    }),
    {
      name: 'climate-ai-store',
      storage: createJSONStorage(() => localStorage),
      // Only persist auth and preferences — not transient chat state
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
        language: state.language,
        city: state.city,
      }),
      onRehydrateStorage: () => (state) => {
        // Restore auth header on app reload
        if (state?.token) {
          apiClient.defaults.headers.common['Authorization'] = `Bearer ${state.token}`
        }
      },
    }
  )
)
