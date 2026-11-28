import React, { useState } from 'react';
import {
  Bot,
  HelpCircle,
  CheckCircle2,
  AlertTriangle,
  ShieldAlert,
  Copy,
  Check,
  Sparkles,
  ArrowRight
} from 'lucide-react';

export default function ExplanationPanel({ reasons = [], aiExplanation = "" }) {
  const [copied, setCopied] = useState(false);

  const handleCopyExplanation = () => {
    if (!aiExplanation) return;
    navigator.clipboard.writeText(aiExplanation);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const renderFormattedExplanation = (text) => {
    if (!text) return null;

    const sections = text.split('\n');
    return sections.map((line, idx) => {
      const trimmed = line.trim();
      if (!trimmed) {
        return <div key={idx} style={{ height: '0.4rem' }}></div>;
      }

      if (trimmed.startsWith('###')) {
        return (
          <h4 key={idx} className="exp-h4">
            {trimmed.replace(/^###\s*/, '')}
          </h4>
        );
      }

      if (trimmed.startsWith('**') && trimmed.endsWith('**')) {
        return (
          <div key={idx} className="exp-section-title">
            {trimmed.replace(/\*\*/g, '')}
          </div>
        );
      }

      if (trimmed.startsWith('- ') || trimmed.startsWith('• ')) {
        const itemContent = trimmed.replace(/^[-•]\s*/, '');
        return (
          <div key={idx} className="exp-bullet-item">
            <span className="exp-bullet-dot">•</span>
            <span
              className="exp-bullet-text"
              dangerouslySetInnerHTML={{
                __html: itemContent.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
              }}
            ></span>
          </div>
        );
      }

      return (
        <p key={idx} className="exp-paragraph">
          {trimmed}
        </p>
      );
    });
  };

  return (
    <div className="card">
      <div className="card-title" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Bot size={20} className="text-primary" />
          <span>AI Evidence Synthesis & Explanation</span>
        </div>

        {aiExplanation && (
          <button
            type="button"
            className="btn-ghost-sm"
            onClick={handleCopyExplanation}
            title="Copy explanation"
          >
            {copied ? (
              <>
                <Check size={13} style={{ color: '#10b981' }} />
                <span style={{ color: '#10b981' }}>Copied</span>
              </>
            ) : (
              <>
                <Copy size={13} />
                <span>Copy</span>
              </>
            )}
          </button>
        )}
      </div>

      {/* AI Explanation Box */}
      <div className="ai-explanation-box-enhanced">
        <div className="ai-explanation-pill">
          <Sparkles size={14} />
          <span>Grounded Gemini Explanation</span>
        </div>

        <div className="explanation-content-enhanced">
          {renderFormattedExplanation(aiExplanation)}
        </div>
      </div>

      {/* Why This Result (Bullet-Point Reasons) */}
      <div className="why-result-section">
        <div className="why-result-header">
          <HelpCircle size={17} className="text-primary" />
          <span>Why This Result? Primary Evaluated Factors</span>
        </div>

        {reasons && reasons.length > 0 ? (
          <div className="reasons-list-enhanced">
            {reasons.map((r, i) => {
              const isPositive = r.toLowerCase().includes('positive');
              const isCritical = r.toLowerCase().includes('critical') || r.toLowerCase().includes('payment');
              return (
                <div
                  key={i}
                  className={`reason-item-card ${isPositive ? 'reason-positive' : isCritical ? 'reason-critical' : 'reason-neutral'}`}
                >
                  <div className="reason-icon-wrapper">
                    {isPositive ? (
                      <CheckCircle2 size={16} />
                    ) : isCritical ? (
                      <ShieldAlert size={16} />
                    ) : (
                      <AlertTriangle size={16} />
                    )}
                  </div>
                  <span className="reason-text">{r}</span>
                </div>
              );
            })}
          </div>
        ) : (
          <p className="no-reasons-text">
            No adverse risk factors identified in this submission.
          </p>
        )}
      </div>
    </div>
  );
}
