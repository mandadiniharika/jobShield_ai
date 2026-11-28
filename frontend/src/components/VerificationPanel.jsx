import React from 'react';
import {
  Globe,
  ExternalLink,
  CheckCircle2,
  XCircle,
  AlertCircle,
  HelpCircle,
  ShieldCheck,
  Search,
  Building,
  MailCheck,
  Link2
} from 'lucide-react';

function StatusBadge({ status }) {
  const norm = (status || 'NOT PROVIDED').toUpperCase();
  let badgeClass = 'not-provided';
  let Icon = HelpCircle;

  if (norm === 'VERIFIED') {
    badgeClass = 'verified';
    Icon = CheckCircle2;
  } else if (norm === 'NOT FOUND') {
    badgeClass = 'not-found';
    Icon = XCircle;
  } else if (norm === 'MISMATCH') {
    badgeClass = 'mismatch';
    Icon = AlertCircle;
  } else if (norm === 'NOT VERIFIED') {
    badgeClass = 'not-verified';
    Icon = HelpCircle;
  } else if (norm === 'UNABLE TO VERIFY') {
    badgeClass = 'unable-to-verify';
    Icon = AlertCircle;
  } else if (norm === 'MATCH') {
    badgeClass = 'verified';
    Icon = CheckCircle2;
  } else if (norm === 'NOT APPLICABLE') {
    badgeClass = 'not-applicable';
    Icon = HelpCircle;
  }

  return (
    <span className={`status-badge-modern ${badgeClass}`}>
      <Icon size={13} />
      <span>{norm}</span>
    </span>
  );
}

export default function VerificationPanel({ web = {} }) {
  return (
    <div className="card">
      <div className="card-title">
        <Globe size={20} className="text-primary" />
        <span>Public Web & Opportunity Verification</span>
      </div>

      <div className="kv-list">
        {/* 1. Organization Existence */}
        <div className="verification-item-card">
          <div className="ver-card-header">
            <div className="ver-card-title-group">
              <Building size={16} className="text-primary" />
              <strong>Organization Web Identity</strong>
            </div>
            <StatusBadge status={web.organization_verification} />
          </div>

          <p className="ver-card-detail">
            {web.organization_details || 'Verified against public registry & corporate domain presence.'}
          </p>

          {web.official_website && (
            <div className="ver-link-box">
              <span>Official Website:</span>
              <a
                href={web.official_website}
                target="_blank"
                rel="noopener noreferrer"
                className="external-org-link"
              >
                {web.official_website}
                <ExternalLink size={12} />
              </a>
            </div>
          )}
        </div>

        {/* 2. Specific Opportunity Verification */}
        <div className="verification-item-card">
          <div className="ver-card-header">
            <div className="ver-card-title-group">
              <Search size={16} className="text-primary" />
              <strong>Specific Opportunity Corroboration</strong>
            </div>
            <StatusBadge status={web.opportunity_verification} />
          </div>

          <p className="ver-card-detail">
            {web.opportunity_details || 'Checks independent public evidence for this specific contest/internship title.'}
          </p>

          {web.opportunity_evidence && web.opportunity_evidence.length > 0 && (
            <div className="corroboration-snippet-card">
              <span className="corroboration-label">Public Corroboration Found:</span>
              <p className="corroboration-text">"{web.opportunity_evidence[0].title}"</p>
              {web.opportunity_evidence[0].snippet && (
                <span className="corroboration-desc">{web.opportunity_evidence[0].snippet}</span>
              )}
            </div>
          )}
        </div>

        {/* 3. URL Reachability */}
        <div className="verification-item-card">
          <div className="ver-card-header">
            <div className="ver-card-title-group">
              <Link2 size={16} className="text-primary" />
              <strong>Opportunity URL Reachability</strong>
            </div>
            <StatusBadge status={web.url_verification} />
          </div>

          <p className="ver-card-detail">
            {web.url_details || 'Active HTTP status check of the submitted registration or posting link.'}
          </p>
        </div>

        {/* 4. Submitted Domain Identity */}
        <div className="verification-item-card">
          <div className="ver-card-header"><div className="ver-card-title-group"><Link2 size={16} className="text-primary"/><strong>Submitted Domain Identity</strong></div><StatusBadge status={web.url_identity_verification}/></div>
          <p className="ver-card-detail">{web.url_identity_details || 'Separates URL reachability from organization identity.'}</p>
        </div>

        {/* 5. Recruiter Email Domain Check */}
        <div className="verification-item-card">
          <div className="ver-card-header">
            <div className="ver-card-title-group">
              <MailCheck size={16} className="text-primary" />
              <strong>Recruiter Email Domain Correlation</strong>
            </div>
            <StatusBadge status={web.email_verification} />
          </div>

          <p className="ver-card-detail">
            {web.email_details || 'Checks whether contact email matches corporate domain or uses free webmail.'}
          </p>
        </div>

        {/* 6. DPIIT Startup Recognition */}
        {web.dpiit_verification && web.dpiit_verification !== 'NOT APPLICABLE' && (
          <div className="verification-item-card">
            <div className="ver-card-header">
              <div className="ver-card-title-group">
                <ShieldCheck size={16} className="text-primary" />
                <strong>Startup India / DPIIT Status</strong>
              </div>
              <StatusBadge status={web.dpiit_verification} />
            </div>

            <p className="ver-card-detail">
              {web.dpiit_details}
            </p>
          </div>
        )}
      </div>

      {/* Educational Callout */}
      <div className="verifier-educational-notice">
        <strong>Important Distinction:</strong>{' '}
        <span>
          <strong>"Not verified" does NOT mean "fake".</strong> New contests, student-run hackathons, or niche startups may have lower web indexing without being malicious.
        </span>
      </div>
    </div>
  );
}
