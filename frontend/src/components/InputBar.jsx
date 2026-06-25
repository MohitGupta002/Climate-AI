import { useRef, useCallback, useState } from 'react'
import { Send } from 'lucide-react'
import { useStore } from '@/store/chatStore'

const QUICK_PROMPTS_EN = [
  '🌡️ Is it safe to go outside today?',
  '🌊 Any flood risk in my area?',
  '💨 What is the air quality right now?',
  '🌿 How can I reduce my carbon footprint?',
  '📋 What government schemes help with climate?',
  '🏥 Heat stroke symptoms and first aid?',
]

const QUICK_PROMPTS_HI = [
  '🌡️ क्या आज बाहर जाना सुरक्षित है?',
  '🌊 मेरे क्षेत्र में बाढ़ का खतरा है?',
  '💨 अभी वायु गुणवत्ता कैसी है?',
  '🌿 मैं अपना कार्बन फुटप्रिंट कैसे कम करूं?',
  '📋 जलवायु के लिए सरकारी योजनाएं?',
  '🏥 लू लगने के लक्षण और प्राथमिक उपचार?',
]

export default function InputBar({ onSend, disabled }) {
  const { language } = useStore()
  const [value, setValue] = useState('')
  const textareaRef = useRef(null)

  const quickPrompts = language === 'hi' ? QUICK_PROMPTS_HI : QUICK_PROMPTS_EN

  const handleSend = useCallback(() => {
    const msg = value.trim()
    if (!msg || disabled) return
    onSend(msg)
    setValue('')
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
    }
  }, [value, disabled, onSend])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleInput = (e) => {
    setValue(e.target.value)
    // Auto-resize textarea
    const el = textareaRef.current
    if (el) {
      el.style.height = 'auto'
      el.style.height = Math.min(el.scrollHeight, 120) + 'px'
    }
  }

  const handleChip = (prompt) => {
    setValue(prompt)
    textareaRef.current?.focus()
  }

  return (
    <div className="input-area">
      {/* Quick prompt chips */}
      <div className="quick-chips" style={{ marginBottom: 10, justifyContent: 'flex-start' }}>
        {quickPrompts.slice(0, 4).map((p, i) => (
          <button
            key={i}
            className="chip"
            onClick={() => handleChip(p)}
            id={`quick-chip-${i}`}
          >
            {p}
          </button>
        ))}
      </div>

      {/* Input bar */}
      <div className="input-bar">
        <textarea
          ref={textareaRef}
          className="input-textarea"
          id="chat-input"
          value={value}
          onChange={handleInput}
          onKeyDown={handleKeyDown}
          placeholder={language === 'hi'
            ? 'जलवायु जोखिम के बारे में पूछें... (Shift+Enter नई पंक्ति)'
            : 'Ask about climate risks, weather, or safety... (Shift+Enter for new line)'
          }
          rows={1}
          disabled={disabled}
        />
        <button
          className="send-btn"
          id="send-btn"
          onClick={handleSend}
          disabled={!value.trim() || disabled}
          aria-label="Send message"
        >
          <Send size={16} />
        </button>
      </div>

      <div className="input-hint">
        {language === 'hi'
          ? 'AI सहायता है — आधिकारिक सरकारी चेतावनी नहीं। आपातकाल में NDMA: 1078 • 112'
          : 'AI assistance only — not an official advisory. Emergency: NDMA 1078 • National 112'
        }
      </div>
    </div>
  )
}
