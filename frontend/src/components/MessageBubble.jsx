import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { format } from 'date-fns'
import { useState } from 'react'
import { ChevronDown, ChevronUp } from 'lucide-react'

function UserBubble({ message }) {
  return (
    <div className="message user" id={`msg-user-${message.id}`}>
      <div className="msg-avatar">👤</div>
      <div>
        <div className="msg-bubble">{message.content}</div>
        <div className="msg-meta" style={{ justifyContent: 'flex-end' }}>
          {message.time && <span>{message.time}</span>}
        </div>
      </div>
    </div>
  )
}

function AssistantBubble({ message }) {
  const [showCitations, setShowCitations] = useState(false)
  const hasCitations = message.citations && message.citations.length > 0

  return (
    <div className="message assistant" id={`msg-assistant-${message.id}`}>
      <div className="msg-avatar">🌍</div>
      <div style={{ flex: 1, maxWidth: '75%' }}>
        <div className="msg-bubble">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {message.content}
          </ReactMarkdown>

          {hasCitations && (
            <div className="citations">
              <button
                onClick={() => setShowCitations(!showCitations)}
                style={{ background: 'none', border: 'none', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 4, color: 'var(--text-muted)', fontSize: 11, fontWeight: 600, padding: 0 }}
              >
                {showCitations ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
                {message.citations.length} Source{message.citations.length > 1 ? 's' : ''}
              </button>
              {showCitations && (
                <div style={{ marginTop: 8 }}>
                  {message.citations.map((c, i) => (
                    <div key={i} className="citation-item">
                      <span style={{ color: 'var(--accent-green)' }}>📚</span>
                      <span style={{ flex: 1 }}>{c.source}</span>
                      <span style={{ color: 'var(--accent-cyan)' }}>{(c.relevance * 100).toFixed(0)}%</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        <div className="msg-meta">
          {message.time && <span>{message.time}</span>}
          {message.model && (
            <span className="msg-model-tag">
              {message.model.includes('gemini') ? '✨ Gemini' :
               message.model.includes('granite') ? '🧠 Granite' : '🤖 AI'}
            </span>
          )}
          {message.language === 'hi' && (
            <span className="msg-model-tag" style={{ color: 'var(--accent-cyan)' }}>हिंदी</span>
          )}
        </div>
      </div>
    </div>
  )
}

export function TypingIndicator() {
  return (
    <div className="message assistant" id="typing-indicator">
      <div className="msg-avatar">🌍</div>
      <div className="typing-indicator">
        <div className="typing-dot" />
        <div className="typing-dot" />
        <div className="typing-dot" />
      </div>
    </div>
  )
}

export default function MessageBubble({ message }) {
  if (message.role === 'user') return <UserBubble message={message} />
  return <AssistantBubble message={message} />
}
