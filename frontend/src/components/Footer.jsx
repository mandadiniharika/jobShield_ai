import React from 'react';
import { Shield, AlertCircle, Info, Lock } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="app-footer">
      <div className="footer-inner">
        <div className="footer-disclaimer-grid">
          <div className="footer-disclaimer-card">
            <strong>
              <Info size={14} style={{ display: 'inline', marginRight: '4px', verticalAlign: '-2px' }} />
              Evidence-Based Screening
            </strong>
            This is an evidence-based screening result, not an absolute guarantee. Missing evidence does not by itself prove fraud, and verified records do not replace personal diligence.
          </div>

          <div className="footer-disclaimer-card">
            <strong>
              <AlertCircle size={14} style={{ display: 'inline', marginRight: '4px', verticalAlign: '-2px', color: '#dc2626' }} />
              Golden Rule of Job Hunting
            </strong>
            Legitimate companies pay you for your work; they do not ask you to pay them. Never send money for registration fees, training fees, or offer letters.
          </div>

          <div className="footer-disclaimer-card">
            <strong>
              <Lock size={14} style={{ display: 'inline', marginRight: '4px', verticalAlign: '-2px', color: '#2563eb' }} />
              Credential Protection
            </strong>
            Do not send money or sensitive information (Aadhaar, PAN, OTP, Bank account details) solely because an opportunity appears legitimate or has an official-sounding name.
          </div>
        </div>

        <div className="footer-bottom">
          <p>
            <strong>JobShield AI</strong> • AI-Based Job & Internship Opportunity Verification System
          </p>
          <p style={{ marginTop: '0.25rem', fontSize: '0.75rem' }}>
            Built with React, Vite, Flask, Scikit-learn, TF-IDF, BeautifulSoup & Google Gemini
          </p>
        </div>
      </div>
    </footer>
  );
}
