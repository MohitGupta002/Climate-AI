import { useStore } from '@/store/chatStore'

const RISK_COLORS = {
  LOW:      { color: '#22c55e', dim: 'rgba(34,197,94,0.12)' },
  MODERATE: { color: '#f59e0b', dim: 'rgba(245,158,11,0.12)' },
  HIGH:     { color: '#ef4444', dim: 'rgba(239,68,68,0.12)' },
  CRITICAL: { color: '#a855f7', dim: 'rgba(168,85,247,0.12)' },
}

function RiskCard({ label, icon, value, unit, level, badge }) {
  const colors = RISK_COLORS[level] || RISK_COLORS.LOW

  return (
    <div
      className="risk-card"
      style={{ '--card-color': colors.color, '--card-color-dim': colors.dim }}
    >
      <div className="risk-card-header">
        <span className="risk-card-label">{icon} {label}</span>
        {badge && <span className="risk-badge">{badge}</span>}
      </div>
      <div className="risk-card-value">
        {value ?? <span style={{ fontSize: 16, color: 'var(--text-muted)' }}>—</span>}
        {value && <span style={{ fontSize: 13, fontWeight: 400, color: 'var(--text-muted)', marginLeft: 4 }}>{unit}</span>}
      </div>
    </div>
  )
}

export default function RiskDashboard() {
  const { riskData, weatherData, aqiData, dashboardLoading } = useStore()

  if (dashboardLoading) {
    return (
      <div className="risk-dashboard loading" id="risk-dashboard">
        <div className="risk-card skeleton">
          <div className="skeleton-line header-skele"></div>
          <div className="skeleton-line value-skele"></div>
        </div>
        <div className="risk-card skeleton">
          <div className="skeleton-line header-skele"></div>
          <div className="skeleton-line value-skele"></div>
        </div>
        <div className="risk-card skeleton">
          <div className="skeleton-line header-skele"></div>
          <div className="skeleton-line value-skele"></div>
        </div>
        <div className="overall-risk-pill skeleton">
          <div className="skeleton-line pill-skele"></div>
        </div>
      </div>
    )
  }

  const heatLevel = riskData?.heat?.level || 'LOW'
  const airLevel  = riskData?.air?.level  || 'LOW'
  const floodLevel = riskData?.flood?.level || 'LOW'
  const overall   = riskData?.overall?.level || 'LOW'
  const overallColor = RISK_COLORS[overall]?.color || '#22c55e'

  const temp = weatherData?.temperature
  const pm25 = aqiData?.pm25
  const humidity = weatherData?.humidity

  return (
    <div className="risk-dashboard" id="risk-dashboard">
      <RiskCard
        label="Heat Risk"
        icon="🌡️"
        value={temp != null ? temp.toFixed(1) : null}
        unit="°C"
        level={heatLevel}
        badge={heatLevel}
      />
      <RiskCard
        label="Air Quality"
        icon="💨"
        value={pm25 != null ? pm25.toFixed(0) : null}
        unit="µg/m³"
        level={airLevel}
        badge={airLevel}
      />
      <RiskCard
        label="Humidity"
        icon="💧"
        value={humidity != null ? humidity : null}
        unit="%"
        level={humidity > 90 ? 'HIGH' : humidity > 70 ? 'MODERATE' : 'LOW'}
        badge={floodLevel + ' Flood'}
      />

      <div className="overall-risk-pill" id="overall-risk-pill">
        <div className="overall-risk-label">Overall</div>
        <div className="overall-risk-level" style={{ color: overallColor }}>
          {riskData?.overall?.icon || '✅'} {overall}
        </div>
      </div>
    </div>
  )
}
