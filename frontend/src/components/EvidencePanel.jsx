import React from 'react';
import {
  Layers,
  Building2,
  DollarSign,
  AlertCircle,
  Clock,
  Lock,
  Phone,
  Mail,
  Globe,
  Award,
  Users,
  ArrowRight,
  ShieldCheck,
  CheckCircle2
} from 'lucide-react';

export default function EvidencePanel({ evidence = {} }) {
  const feeRequired = evidence.fee_required;
  const feeAmount = evidence.fee_amount || 'None';
  const feeType = evidence.fee_type || 'None';
  const compensation = Array.isArray(evidence.compensation)
    ? evidence.compensation.join(', ')
    : (evidence.compensation || 'None mentioned in posting');

  return (
    <div className="card">
      <div className="card-title">
        <Layers size={20} className="text-primary" />
        <span>Extracted Evidence & Entity Separation</span>
      </div>

      {/* Visual Pipeline Hierarchy for Entity Disambiguation */}
      <div className="entity-flow-diagram">
        <div className="flow-step">
          <span className="flow-label">1. Claimed Org</span>
          <div className="flow-value-box org-box">
            <Building2 size={14} className="text-primary" />
            <strong title={evidence.organization}>{evidence.organization || 'Not identified'}</strong>
          </div>
        </div>

        <ArrowRight size={16} className="flow-arrow" />

        <div className="flow-step">
          <span className="flow-label">2. Platform</span>
          <div className="flow-value-box platform-box">
            <span>{evidence.platform || evidence.registration_platform || 'Direct'}</span>
          </div>
        </div>

        <ArrowRight size={16} className="flow-arrow" />

        <div className="flow-step">
          <span className="flow-label">3. Opportunity</span>
          <div className="flow-value-box opp-box">
            <Award size={14} className="text-primary" />
            <strong title={evidence.opportunity_name}>{evidence.opportunity_name || 'Opportunity'}</strong>
          </div>
        </div>
      </div>

      {/* Fee vs Compensation Comparison Callout */}
      <div className="fee-comp-comparison-card">
        {feeRequired ? (
          <div className="fee-highlight-banner active-fee">
            <div className="fee-banner-icon">
              <AlertCircle size={24} />
            </div>
            <div className="fee-banner-body">
              <div className="fee-banner-head">
                <span className="fee-danger-badge">PAYMENT DEMANDED</span>
                <span className="fee-amount-display">{feeAmount}</span>
                <span className="fee-type-text">({feeType})</span>
              </div>
              <p className="fee-explanation">
                <strong>Payment signal:</strong> An upfront fee was detected. Confirm whether this is an educational/training charge or a condition of employment before paying.
              </p>
            </div>
          </div>
        ) : (
          <div className="fee-highlight-banner safe-fee">
            <div className="fee-banner-icon safe-icon">
              <CheckCircle2 size={24} />
            </div>
            <div className="fee-banner-body">
              <div className="fee-banner-head">
                <span className="fee-safe-badge">NO FEES REQUIRED</span>
                <span className="fee-safe-sub">Zero upfront payment detected</span>
              </div>
              <p className="fee-explanation">
                No application, registration, examination, or certificate fee requested in the posting.
              </p>
            </div>
          </div>
        )}

        <div className="compensation-strip">
          <span className="comp-label">Student Compensation / Stipend:</span>
          <strong className="comp-value">{compensation}</strong>
          <span className="comp-note">(Strictly separated from fee data)</span>
        </div>
      </div>

      {/* Detailed Entity Breakdowns */}
      <div className="kv-list">
        {evidence.content_provider && evidence.content_provider !== 'Not specified' && (
          <div className="kv-item">
            <div className="kv-item-row">
              <span className="kv-key">Academic Content Provider</span>
              <span className="kv-value highlight-accent">{evidence.content_provider}</span>
            </div>
            <div className="kv-value-sub">
              Curriculum creator (differentiated from hosting organization)
            </div>
          </div>
        )}

        {evidence.support_provider && evidence.support_provider !== 'Not specified' && (
          <div className="kv-item">
            <div className="kv-item-row">
              <span className="kv-key">Operational / Support Partner</span>
              <span className="kv-value">{evidence.support_provider}</span>
            </div>
          </div>
        )}

        <div className="kv-item">
          <div className="kv-item-row">
            <span className="kv-key">Communication Channel</span>
            <span className="kv-value">{evidence.communication_platform || 'Direct'}</span>
          </div>
        </div>

        <div className="kv-item">
          <div className="kv-item-row">
            <span className="kv-key">Registration Gateway</span>
            <span className="kv-value">{evidence.registration_platform || 'Website'}</span>
          </div>
          <div className="kv-value-sub">
            Gateway URLs (e.g. Easebuzz, Google Forms) are not mistaken for company identities.
          </div>
        </div>

        {/* Urgency & Risk Triggers */}
        {evidence.urgency_detected && (
          <div className="kv-item alert-border-amber">
            <div className="kv-item-row">
              <span className="kv-key">Urgency Signals</span>
              <span className="kv-value amber-text">
                {evidence.urgency_indicators?.join(', ') || 'Urgency Detected'}
              </span>
            </div>
          </div>
        )}

        {evidence.guaranteed_job && (
          <div className="kv-item alert-border-amber">
            <div className="kv-item-row">
              <span className="kv-key">Recruitment Claim</span>
              <span className="kv-value amber-text">
                100% Placement / Direct Appointment Promise
              </span>
            </div>
          </div>
        )}

        {evidence.sensitive_information_requests && evidence.sensitive_information_requests.length > 0 && (
          <div className="kv-item alert-border-red">
            <div className="kv-item-row">
              <span className="kv-key">Sensitive IDs Requested</span>
              <span className="kv-value red-text">
                {evidence.sensitive_information_requests.join(', ')}
              </span>
            </div>
          </div>
        )}

        {/* Contact Evidence Chips */}
        {(evidence.urls?.length > 0 || evidence.emails?.length > 0 || evidence.phone_numbers?.length > 0) && (
          <div className="kv-item">
            <span className="kv-key" style={{ marginBottom: '0.4rem' }}>Extracted Contact Channels</span>
            <div className="contact-chips-container">
              {evidence.urls?.map((u, i) => (
                <a
                  key={i}
                  href={u}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="contact-chip chip-url"
                  title={u}
                >
                  <Globe size={13} />
                  <span>{u}</span>
                </a>
              ))}
              {evidence.emails?.map((em, i) => (
                <div key={i} className="contact-chip chip-email">
                  <Mail size={13} />
                  <span>{em}</span>
                </div>
              ))}
              {evidence.phone_numbers?.map((p, i) => (
                <div key={i} className="contact-chip chip-phone">
                  <Phone size={13} />
                  <span>{p}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
