import { useEffect, useState } from 'react'
import { useStore } from '@/store/chatStore'

export default function NatureTree() {
  const { city } = useStore()
  const [scrollPercent, setScrollPercent] = useState(0)

  useEffect(() => {
    // Reset root growth on city change
    document.documentElement.style.setProperty('--tree-root-grow', '0')
    setScrollPercent(0)

    let maxProgress = 0
    let intervalId

    const attachScrollListener = () => {
      const chatArea = document.getElementById('chat-area')
      if (!chatArea) return false

      const handleScroll = () => {
        const { scrollTop, scrollHeight, clientHeight } = chatArea
        const totalScrollable = scrollHeight - clientHeight
        if (totalScrollable <= 0) return

        const progress = Math.min(Math.max(scrollTop / totalScrollable, 0), 1)
        if (progress > maxProgress) {
          maxProgress = progress
          const val = maxProgress * 100
          setScrollPercent(val)
          document.documentElement.style.setProperty('--tree-root-grow', val.toString())
        }
      }

      chatArea.addEventListener('scroll', handleScroll)
      // Run once
      handleScroll()

      // Also listen to mutations/resizes to check if scrollable changes
      const observer = new MutationObserver(handleScroll)
      observer.observe(chatArea, { childList: true, subtree: true })

      return () => {
        chatArea.removeEventListener('scroll', handleScroll)
        observer.disconnect()
      }
    }

    // Try to attach immediately
    let cleanup = attachScrollListener()

    // If not found, poll for it
    if (!cleanup) {
      intervalId = setInterval(() => {
        cleanup = attachScrollListener()
        if (cleanup) {
          clearInterval(intervalId)
        }
      }, 100)
    }

    return () => {
      if (cleanup) cleanup()
      if (intervalId) clearInterval(intervalId)
    }
  }, [city])

  return (
    <div className="tree-column" id="tree-column">
      <div className="tree-header">
        <h3>📍 {city}</h3>
        <p>Ecological Root System: <span className="root-progress-pct">{scrollPercent.toFixed(0)}%</span></p>
      </div>

      <div className="tree-svg-container">
        <svg viewBox="0 0 400 800" className="tree-svg">
          <defs>
            {/* Trunk wood gradient */}
            <linearGradient id="trunk-grad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#8c6246" />
              <stop offset="50%" stopColor="#5c3a21" />
              <stop offset="100%" stopColor="#2e1a0c" />
            </linearGradient>

            {/* Glowing magic roots gradient */}
            <linearGradient id="root-grad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#5c3a21" />
              <stop offset="30%" stopColor="#8c5a3c" />
              <stop offset="70%" stopColor="#00d4aa" />
              <stop offset="100%" stopColor="#06b6d4" />
            </linearGradient>

            {/* Leaf gradients */}
            <linearGradient id="leaf-grad-1" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor="#00d4aa" />
              <stop offset="100%" stopColor="#06b6d4" />
            </linearGradient>
            <linearGradient id="leaf-grad-2" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor="#10b981" />
              <stop offset="100%" stopColor="#059669" />
            </linearGradient>
            <linearGradient id="leaf-grad-3" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor="#34d399" />
              <stop offset="100%" stopColor="#0d9488" />
            </linearGradient>

            {/* Glowing root glow effect */}
            <filter id="glow-root" x="-25%" y="-25%" width="150%" height="150%">
              <feGaussianBlur stdDeviation="4" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {/* Glowing floating canopy particles */}
          <g fill="#00d4aa" opacity="0.6">
            <circle cx="120" cy="80" r="4" />
            <circle cx="280" cy="80" r="3" />
            <circle cx="70" cy="140" r="4" />
            <circle cx="330" cy="140" r="3" />
            <circle cx="170" cy="60" r="5" />
            <circle cx="230" cy="60" r="3" />
          </g>

          {/* Lush Banyan Leaf Canopy */}
          <g>
            <circle cx="200" cy="120" r="70" fill="url(#leaf-grad-1)" opacity="0.85" />
            <circle cx="140" cy="150" r="65" fill="url(#leaf-grad-2)" opacity="0.85" />
            <circle cx="260" cy="150" r="65" fill="url(#leaf-grad-3)" opacity="0.85" />
            <circle cx="95" cy="190" r="55" fill="url(#leaf-grad-1)" opacity="0.8" />
            <circle cx="305" cy="190" r="55" fill="url(#leaf-grad-2)" opacity="0.8" />
            <circle cx="200" cy="180" r="75" fill="url(#leaf-grad-3)" opacity="0.9" />
          </g>

          {/* Tree Trunk & Branches */}
          <g>
            {/* Left Branch */}
            <path d="M 160 270 Q 120 220, 90 200 Q 80 180, 100 180 Q 130 190, 170 240 Z" fill="url(#trunk-grad)" />
            {/* Right Branch */}
            <path d="M 240 270 Q 280 220, 310 200 Q 320 180, 300 180 Q 270 190, 230 240 Z" fill="url(#trunk-grad)" />
            {/* Center Main Trunk */}
            <path d="M 160 400 Q 170 320, 150 250 T 170 180 Q 200 170, 230 180 T 250 250 Q 230 320, 240 400 Z" fill="url(#trunk-grad)" />
          </g>

          {/* Underground Soil Layer Container */}
          <rect x="20" y="400" width="360" height="370" rx="16" fill="rgba(8, 13, 26, 0.45)" stroke="var(--border)" strokeWidth="1.5" />
          <line x1="20" y1="400" x2="380" y2="400" stroke="var(--accent-green)" strokeWidth="2.5" strokeLinecap="round" />

          {/* Soil organic dots for details */}
          <g fill="var(--text-muted)" opacity="0.3">
            <circle cx="50" cy="450" r="2" />
            <circle cx="120" cy="480" r="1.5" />
            <circle cx="90" cy="520" r="2" />
            <circle cx="310" cy="460" r="1.5" />
            <circle cx="350" cy="530" r="2" />
            <circle cx="280" cy="495" r="1.5" />
            <circle cx="160" cy="620" r="2" />
            <circle cx="220" cy="640" r="1.5" />
          </g>

          {/* Dynamic Glowing Roots */}
          <g stroke="url(#root-grad)" strokeLinecap="round" fill="none" filter="url(#glow-root)">
            {/* Root 1 - Left main */}
            <path className="tree-root-path" strokeWidth="5.5" pathLength="100" d="M 175 400 Q 160 480, 110 540 T 90 680 T 120 760" />
            {/* Root 2 - Center left */}
            <path className="tree-root-path" strokeWidth="4.5" pathLength="100" d="M 190 400 Q 185 490, 150 560 T 170 690 T 160 765" />
            {/* Root 3 - Center right */}
            <path className="tree-root-path" strokeWidth="4.5" pathLength="100" d="M 210 400 Q 215 480, 250 560 T 230 690 T 240 765" />
            {/* Root 4 - Right main */}
            <path className="tree-root-path" strokeWidth="5.5" pathLength="100" d="M 225 400 Q 240 480, 290 540 T 310 680 T 280 760" />
            
            {/* Fine/branching roots */}
            <path className="tree-root-path" strokeWidth="2.5" pathLength="100" d="M 110 540 Q 75 600, 60 670 T 70 740" />
            <path className="tree-root-path" strokeWidth="2.5" pathLength="100" d="M 290 540 Q 325 600, 340 670 T 330 740" />
            <path className="tree-root-path" strokeWidth="2" pathLength="100" d="M 150 560 Q 120 620, 135 710" />
            <path className="tree-root-path" strokeWidth="2" pathLength="100" d="M 250 560 Q 280 620, 265 710" />
          </g>
        </svg>
      </div>
    </div>
  )
}
