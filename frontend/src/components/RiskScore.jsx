import React from 'react';
import {
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  Info,
  Share2,
  CheckCircle,
  Copy,
  Printer
} from 'lucide-react';

export default function RiskScore({ riskScore = 0, riskLevel = "LOW RISK", onCopyReport }) {
  // Determine severity profile
  let theme = {
    bgGradient: "linear-gradient(135deg, #065f46 0%, #047857 100%)",
    meterColor: "#10b981",
    tagBg: "#ecfdf5",
    tagColor: "#059669",
    borderColor: "#a7f3d0",
    icon: ShieldCheck,
    title: "Low Risk Profile",
    subtext: "Current evidence produces a lower internal screening score; continue normal due diligence."
  };

  if (riskLevel === "INSUFFICIENT EVIDENCE") {
    theme = { bgGradient: "linear-gradient(135deg, #334155 0%, #475569 100%)", meterColor: "#94a3b8", tagBg: "#f1f5f9", tagColor: "#475569", borderColor: "#cbd5e1", icon: Info, title: "Insufficient Evidence", subtext: "The available evidence is not strong enough for a confident legitimacy assessment." };
  } else if (riskLevel === "HIGH RISK" || riskScore >= 60) {
    theme = {
      bgGradient: "linear-gradient(135deg, #991b1b 0%, #b91c1c 100%)",
      meterColor: "#ef4444",
      tagBg: "#fef2f2",
      tagColor: "#dc2626",
      borderColor: "#fecaca",
      icon: ShieldAlert,
      title: "High Risk Detected",
      subtext: "Multiple significant risk indicators were detected. Review the evidence before proceeding."
    };
  } else if (riskLevel === "SUSPICIOUS" || riskScore >= 30) {
    theme = {
      bgGradient: "linear-gradient(135deg, #92400e 0%, #b45309 100%)",
      meterColor: "#f59e0b",
      tagBg: "#fffbeb",
      tagColor: "#d97706",
      borderColor: "#fde68a",
      icon: AlertTriangle,
      title: "Caution Advised",
      subtext: "Mixed signals detected. Review the evidence and verify through official channels."
    };
  }

  const IconComponent = theme.icon;

  // Calculate SVG speedometer arc
  // Radius = 70, circumference = 2 * PI * 70 = 439.82
  // We use a semi-circle or 240 degree gauge
  const radius = 64;
  const strokeWidth = 10;
  const circumference = 2 * Math.PI * radius;
  // Arc angle of 240 degrees (leaving 120 deg gap at bottom)
  const arcLength = circumference * 0.75;
  const progressOffset = arcLength - (riskScore / 100) * arcLength;

  return (
    <div className="risk-score-card-modern" style={{ background: theme.bgGradient }}>
      <div className="risk-card-ambient-glow"></div>

      <div className="score-top-bar">
        <div className="score-header-title">
          <span className="score-kicker">Multi-Signal Evidence Screening</span>
          <h2 className="score-headline">{theme.title}</h2>
          <p className="score-subtext">{theme.subtext}</p>
        </div>

        <div className="score-badge-pill" style={{ backgroundColor: 'rgba(255, 255, 255, 0.18)', border: '1px solid rgba(255, 255, 255, 0.35)' }}>
          <IconComponent size={20} className="badge-icon-pulse" />
          <span>{riskLevel}</span>
        </div>
      </div>

      <div className="score-body-grid">
        {/* Radial Gauge */}
        <div className="gauge-container">
          <svg className="gauge-svg" viewBox="0 0 160 160">
            {/* Background track arc */}
            <circle
              className="gauge-track"
              cx="80"
              cy="80"
              r={radius}
              stroke="rgba(255, 255, 255, 0.2)"
              strokeWidth={strokeWidth}
              fill="transparent"
              strokeDasharray={arcLength}
              strokeDashoffset={0}
              transform="rotate(135 80 80)"
              strokeLinecap="round"
            />
            {/* Progress arc */}
            <circle
              className="gauge-progress"
              cx="80"
              cy="80"
              r={radius}
              stroke="#ffffff"
              strokeWidth={strokeWidth + 1}
              fill="transparent"
              strokeDasharray={arcLength}
              strokeDashoffset={progressOffset}
              transform="rotate(135 80 80)"
              strokeLinecap="round"
              style={{
                transition: "stroke-dashoffset 1.2s cubic-bezier(0.16, 1, 0.3, 1)",
                filter: "drop-shadow(0 0 6px rgba(255,255,255,0.6))"
              }}
            />
          </svg>

          {/* Centered number display */}
          <div className="gauge-center-text">
            <span className="gauge-number">{riskScore}</span>
            <span className="gauge-scale">/ 100</span>
            <span className="gauge-caption">RISK SCORE</span>
          </div>
        </div>

        {/* Breakdown & Scale Guide */}
        <div className="score-breakdown-info">
          <div className="score-scale-legend">
            <div className={`legend-item ${riskScore <= 29 ? 'active' : ''}`}>
              <div className="legend-marker" style={{ background: '#10b981' }}></div>
              <div className="legend-text">
                <strong>LOW RISK</strong>
                <span>0 – 29</span>
              </div>
            </div>

            <div className={`legend-item ${riskScore >= 30 && riskScore <= 59 ? 'active' : ''}`}>
              <div className="legend-marker" style={{ background: '#f59e0b' }}></div>
              <div className="legend-text">
                <strong>SUSPICIOUS</strong>
                <span>30 – 59</span>
              </div>
            </div>

            <div className={`legend-item ${riskScore >= 60 ? 'active' : ''}`}>
              <div className="legend-marker" style={{ background: '#ef4444' }}></div>
              <div className="legend-text">
                <strong>HIGH RISK</strong>
                <span>60 – 100</span>
              </div>
            </div>
          </div>

          {/* Legal / Screening Notice */}
          <div className="score-notice-panel">
            <div className="notice-icon-wrapper">
              <Info size={16} />
            </div>
            <div className="notice-content">
              <strong>Evidence-Based Screening Notice:</strong> This score is an internal heuristic index combining ML probability, rule flags, and live web corroboration. It is not a mathematical probability of fraud.
              <div className="notice-bullet-list">
                <span>• Missing evidence does not by itself prove fraud.</span>
                <span>• Never transfer funds or sensitive credentials regardless of score.</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
