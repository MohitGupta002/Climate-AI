import { useEffect, useRef, useCallback } from 'react'
import { format } from 'date-fns'
import toast from 'react-hot-toast'
import { useStore } from '@/store/chatStore'
import { sendChat } from '@/api/client'
import MessageBubble, { TypingIndicator } from './MessageBubble'
import InputBar from './InputBar'

let msgIdCounter = 0
const nextId = () => ++msgIdCounter

const WELCOME_QUICK_PROMPTS_EN = [
  '🌡️ Is Delhi safe from heatwave today?',
  '🌊 Flood risk in Mumbai this week?',
  '💨 How bad is the air quality in Bangalore?',
  '🌿 Tell me about NAPCC missions',
  '📋 How to prepare for floods?',
  '🏥 Heat stroke first aid steps',
]

const WELCOME_QUICK_PROMPTS_HI = [
  '🌡️ क्या आज दिल्ली में लू का खतरा है?',
  '🌊 इस हफ्ते मुंबई में बाढ़ का खतरा?',
  '💨 बंगलोर में वायु गुणवत्ता कैसी है?',
  '🌿 NAPCC मिशन क्या हैं?',
  '📋 बाढ़ की तैयारी कैसे करें?',
  '🏥 लू लगने पर क्या करें?',
]

export default function ChatWindow() {
  const bottomRef = useRef(null)
  const {
    messages, addMessage, isLoading, setLoading,
    city, language, isAuthenticated, activeSessionId,
    setEnvironmentalData,
  } = useStore()

  // Auto-scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  const handleSend = useCallback(async (text) => {
    // Optimistically add user message
    addMessage({
      id: nextId(),
      role: 'user',
      content: text,
      time: format(new Date(), 'HH:mm'),
    })
    setLoading(true)

    try {
      const res = await sendChat(text, city, activeSessionId, language)
      const data = res.data

      // Update environmental data in store for dashboard
      setEnvironmentalData(data.risk, data.weather, data.aqi)

      addMessage({
        id: nextId(),
        role: 'assistant',
        content: data.answer,
        model: data.model,
        language: data.language,
        citations: data.citations,
        time: format(new Date(), 'HH:mm'),
      })
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Failed to get a response. Please try again.'
      toast.error(errMsg, { duration: 4000 })
      addMessage({
        id: nextId(),
        role: 'assistant',
        content: `❌ **Error**: ${errMsg}\n\nPlease check that the backend is running at \`localhost:8000\`.`,
        time: format(new Date(), 'HH:mm'),
      })
    } finally {
      setLoading(false)
    }
  }, [city, language, activeSessionId, addMessage, setLoading, setEnvironmentalData])

  const quickPrompts = language === 'hi' ? WELCOME_QUICK_PROMPTS_HI : WELCOME_QUICK_PROMPTS_EN
  const isEmpty = messages.length === 0

  return (
    <>
      {/* Scrollable message area */}
      <div className="chat-area" id="chat-area">
        {isEmpty ? (
          <div className="chat-welcome">
            <div className="welcome-icon">🌍</div>
            <h2 className="welcome-title">
              {language === 'hi' ? 'AI जलवायु जोखिम सहायक' : 'AI Climate Risk Assistant'}
            </h2>
            <p className="welcome-subtitle">
              {language === 'hi'
                ? `${city} के लिए वास्तविक समय जलवायु जोखिम, मौसम अलर्ट, वायु गुणवत्ता डेटा और SDG 13 के अनुरूप सुरक्षा सलाह प्राप्त करें।`
                : `Get real-time climate risk analysis, heatwave alerts, air quality data, and actionable safety advice for ${city}. Powered by IBM Granite & Gemini AI, grounded in IPCC & NDMA guidelines.`
              }
            </p>

            <div className="quick-chips" id="welcome-chips">
              {quickPrompts.map((p, i) => (
                <button
                  key={i}
                  className="chip"
                  onClick={() => handleSend(p)}
                  id={`welcome-chip-${i}`}
                >
                  {p}
                </button>
              ))}
            </div>

            {!isAuthenticated && (
              <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 8 }}>
                💡 {language === 'hi'
                  ? 'बातचीत सहेजने के लिए साइन इन करें।'
                  : 'Sign in to save your conversations across sessions.'
                }
              </p>
            )}
          </div>
        ) : (
          <>
            {messages.map(msg => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
            {isLoading && <TypingIndicator />}
            <div ref={bottomRef} />
          </>
        )}
      </div>

      {/* Fixed input bar */}
      <InputBar onSend={handleSend} disabled={isLoading} />
    </>
  )
}
