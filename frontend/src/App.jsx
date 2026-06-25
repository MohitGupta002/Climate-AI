import { useEffect } from 'react'
import { Toaster } from 'react-hot-toast'
import { useStore } from '@/store/chatStore'
import Sidebar from '@/components/Sidebar'
import Header from '@/components/Header'
import RiskDashboard from '@/components/RiskDashboard'
import ChatWindow from '@/components/ChatWindow'
import NatureTree from '@/components/NatureTree'
import AuthModal from '@/components/AuthModal'

export default function App() {
  const { authModalOpen, city, fetchEnvironmentalData } = useStore()

  useEffect(() => {
    fetchEnvironmentalData(city)
  }, [city, fetchEnvironmentalData])

  return (
    <>
      <div className="app-layout">
        <Sidebar />

        <div className="main-area">
          <Header />
          <RiskDashboard />
          <div className="content-container">
            <div className="chat-column">
              <ChatWindow />
            </div>
            <NatureTree />
          </div>
        </div>
      </div>

      {authModalOpen && <AuthModal />}

      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: 'var(--bg-card)',
            color: 'var(--text-primary)',
            border: '1px solid var(--border-md)',
            fontFamily: 'var(--font-sans)',
            fontSize: '13px',
          },
          success: { iconTheme: { primary: '#00d4aa', secondary: '#000' } },
          error:   { iconTheme: { primary: '#ef4444', secondary: '#fff' } },
        }}
      />
    </>
  )
}
