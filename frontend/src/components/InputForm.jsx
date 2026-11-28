import React, { useState } from 'react';
import {
  FileText,
  Building,
  Link as LinkIcon,
  Mail,
  Phone,
  User,
  AlertTriangle,
  Play,
  RotateCcw,
  Sparkles,
  PhoneCall,
  Clipboard,
  Check,
  HelpCircle,
  ShieldCheck,
  ShieldAlert
} from 'lucide-react';

const PRESET_CASES = [
  {
    id: 'test1',
    title: 'TCS CodeVita',
    tag: 'Competition example',
    tagColor: 'green',
    icon: ShieldCheck,
    note: 'Context-sensitive contest urgency, platform separation (Campus Commune), zero fee.',
    data: {
      source: "WhatsApp / SMS",
      company: "",
      url: "https://campuscommune.tcsapps.com",
      email: "",
      phone: "",
      recruiter: "",
      text: `URGENT REQUIREMENT STEPS FROM TCS.
Register on Campus Commune.
Register for CodeVita.`
    }
  },
  {
    id: 'test2',
    title: 'GPU Programming Virtual Internship',
    tag: 'Internship + fee',
    tagColor: 'amber',
    icon: AlertTriangle,
    note: 'Extracts ₹549 as an Internship Fee (NEVER as compensation), separates Easebuzz & WhatsApp.',
    data: {
      source: "WhatsApp / SMS",
      company: "GVPCEW",
      url: "https://forms.easebuzz.in/register/CSCX14dj/gvpcew2026",
      email: "",
      phone: "",
      recruiter: "CSC India Support",
      text: `Dear Students,

This is a very good opportunity to do a virtual internship on GPU Programming.

Only a limited number of seats are available.

Content Provided by Johns Hopkins University, Maryland, USA.

Internship Fee: Rs. 549/- for 4-Month Virtual Internship.

Registration Link:
https://forms.easebuzz.in/register/CSCX14dj/gvpcew2026

WhatsApp Group:
https://chat.whatsapp.com/FsrVw2NtUbIBq48n9k3Wpe

GVPCEW is pleased to introduce the Graphical Processing Unit (GPU) Programming
offered by Johns Hopkins University as a Virtual Internship Program.

CSC India will provide end-to-end support.`
    }
  },
  {
    id: 'test3',
    title: 'Job Opportunity with Multiple Risk Signals',
    tag: 'Risk-signal example',
    tagColor: 'red',
    icon: ShieldAlert,
    note: 'Demands ₹1,499 registration fee, guarantees job, asks for Aadhaar & Bank details.',
    data: {
      source: "WhatsApp / SMS",
      company: "Apex Global Tech",
      url: "http://bit.ly/instant-data-entry-hiring",
      email: "hr.apex.global@gmail.com",
      phone: "+91 9876543210",
      recruiter: "Pooja Verma",
      text: `URGENT REQUIREMENT: Earn ₹50,000 per month from home!
No interview required, 100% placement guaranteed.
Daily payout. Immediate joining. Limited seats left!
To secure your offer letter and work kit, pay registration & processing fee of ₹1,499.
Submit your Aadhaar card, PAN card, and Bank account details to start immediately.`
    }
  }
];

export default function InputForm({ onVerify, loading }) {
  const [formData, setFormData] = useState({
    text: '',
    source: 'WhatsApp / SMS',
    company: '',
    url: '',
    email: '',
    phone: '',
    recruiter: '',
    phoneClaims: {
      claimedCompany: '',
      paymentRequested: '',
      otherClaims: ''
    }
  });

  const [activePreset, setActivePreset] = useState(null);
  const [pasteSuccess, setPasteSuccess] = useState(false);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value
    }));
  };

  const handlePhoneClaimChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      phoneClaims: {
        ...prev.phoneClaims,
        [name]: value
      }
    }));
  };

  const loadPreset = (preset) => {
    setFormData({
      text: preset.data.text,
      source: preset.data.source,
      company: preset.data.company || '',
      url: preset.data.url || '',
      email: preset.data.email || '',
      phone: preset.data.phone || '',
      recruiter: preset.data.recruiter || '',
      phoneClaims: { claimedCompany: '', paymentRequested: '', otherClaims: '' }
    });
    setActivePreset(preset.id);
  };

  const handlePasteClipboard = async () => {
    try {
      const text = await navigator.clipboard.readText();
      if (text) {
        setFormData((prev) => ({ ...prev, text: text }));
        setPasteSuccess(true);
        setTimeout(() => setPasteSuccess(false), 2000);
      }
    } catch (err) {
      alert("Please allow clipboard permissions or paste directly using Ctrl+V.");
    }
  };

  const handleClear = () => {
    setFormData({
      text: '',
      source: 'WhatsApp / SMS',
      company: '',
      url: '',
      email: '',
      phone: '',
      recruiter: '',
      phoneClaims: { claimedCompany: '', paymentRequested: '', otherClaims: '' }
    });
    setActivePreset(null);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!formData.text.trim() && !formData.url.trim() && !formData.phone.trim()) {
      alert("Please enter opportunity text, a URL, or recruiter details.");
      return;
    }

    let payloadText = formData.text;
    if (formData.source === 'Phone Call') {
      const claims = [];
      if (formData.phoneClaims.claimedCompany) {
        claims.push(`Company claimed by caller: ${formData.phoneClaims.claimedCompany}`);
      }
      if (formData.phoneClaims.paymentRequested) {
        claims.push(`Payment request: ${formData.phoneClaims.paymentRequested}`);
      }
      if (formData.phoneClaims.otherClaims) {
        claims.push(`Other caller claims: ${formData.phoneClaims.otherClaims}`);
      }
      if (claims.length > 0) {
        payloadText = `${payloadText}\n\n[Phone Call Details]\n${claims.join('\n')}`;
      }
    }

    onVerify({
      ...formData,
      text: payloadText,
      company: formData.company || (formData.source === 'Phone Call' ? formData.phoneClaims.claimedCompany : '')
    });
  };

  const isPhoneCall = formData.source === 'Phone Call';
  const charCount = formData.text.length;

  return (
    <div className="card input-card-container">
      {/* Header bar with actions */}
      <div className="input-card-header">
        <div className="card-title" style={{ marginBottom: 0 }}>
          <FileText size={22} className="text-primary" />
          <span>Opportunity Input & Source Details</span>
        </div>

        <div className="header-actions">
          {formData.text && (
            <button
              type="button"
              className="btn-ghost-sm"
              onClick={handleClear}
              title="Reset all inputs"
            >
              <RotateCcw size={14} />
              <span>Clear</span>
            </button>
          )}
        </div>
      </div>

      {/* Preset Scenario Cards */}
      <div className="preset-scenarios-section">
        <div className="preset-header-label">
          <Sparkles size={15} className="text-primary" />
          <span>Select a sample input to test the verification pipeline:</span>
        </div>

        <div className="preset-cards-grid">
          {PRESET_CASES.map((preset) => {
            const Icon = preset.icon;
            const isSelected = activePreset === preset.id;
            return (
              <div
                key={preset.id}
                className={`preset-card ${isSelected ? 'selected' : ''}`}
                onClick={() => loadPreset(preset)}
                role="button"
                tabIndex={0}
              >
                <div className="preset-card-top">
                  <span className="preset-title">{preset.title}</span>
                  <span className={`preset-badge badge-${preset.tagColor}`}>
                    {preset.tag}
                  </span>
                </div>
                <p className="preset-note">{preset.note}</p>
              </div>
            );
          })}
        </div>
      </div>

      <form onSubmit={handleSubmit} className="input-form-body">
        {/* Source Dropdown & Channel Selection */}
        <div className="form-group">
          <div className="form-label-row">
            <label className="form-label" htmlFor="source">
              Opportunity Source Channel
            </label>
            <span className="form-hint">Where did you receive this message?</span>
          </div>

          <select
            id="source"
            name="source"
            className="form-select"
            value={formData.source}
            onChange={handleInputChange}
          >
            <option value="WhatsApp / SMS">WhatsApp / SMS</option>
            <option value="Email">Email</option>
            <option value="LinkedIn">LinkedIn</option>
            <option value="Job Portal">Job Portal</option>
            <option value="Company Website">Company Website</option>
            <option value="College / Campus">College / Campus</option>
            <option value="Phone Call">Phone Call</option>
            <option value="Other">Other</option>
          </select>
        </div>

        {/* Specialized Phone Call Interface */}
        {isPhoneCall && (
          <div className="phone-call-card-enhanced">
            <div className="phone-call-banner-head">
              <div className="phone-badge-icon">
                <PhoneCall size={18} />
              </div>
              <div className="phone-badge-text">
                <strong>Cold Call / Recruiter Phone Screening</strong>
                <p>Phone number alone does not establish recruiter identity. Additional evidence is required.</p>
              </div>
            </div>

            <div className="form-grid-3" style={{ marginTop: '1rem' }}>
              <div className="form-group">
                <label className="form-label">Claimed Company</label>
                <input
                  type="text"
                  name="claimedCompany"
                  placeholder="e.g. TCS, Google, Infosys"
                  className="form-input"
                  value={formData.phoneClaims.claimedCompany}
                  onChange={handlePhoneClaimChange}
                />
              </div>

              <div className="form-group">
                <label className="form-label">Did Caller Request Any Fee?</label>
                <input
                  type="text"
                  name="paymentRequested"
                  placeholder="e.g. ₹500 refundable security fee"
                  className="form-input"
                  value={formData.phoneClaims.paymentRequested}
                  onChange={handlePhoneClaimChange}
                />
              </div>

              <div className="form-group">
                <label className="form-label">Other Specific Claims</label>
                <input
                  type="text"
                  name="otherClaims"
                  placeholder="e.g. Direct selection without interview"
                  className="form-input"
                  value={formData.phoneClaims.otherClaims}
                  onChange={handlePhoneClaimChange}
                />
              </div>
            </div>
          </div>
        )}

        {/* Main Textarea */}
        <div className="form-group">
          <div className="form-label-row">
            <label className="form-label" htmlFor="text">
              Paste job/internship opportunity here
            </label>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <button
                type="button"
                className="btn-paste-clipboard"
                onClick={handlePasteClipboard}
              >
                {pasteSuccess ? (
                  <>
                    <Check size={13} style={{ color: '#10b981' }} />
                    <span style={{ color: '#10b981' }}>Pasted!</span>
                  </>
                ) : (
                  <>
                    <Clipboard size={13} />
                    <span>Paste Clipboard</span>
                  </>
                )}
              </button>
              <span className="char-counter">{charCount} characters</span>
            </div>
          </div>

          <textarea
            id="text"
            name="text"
            className="form-textarea-enhanced"
            rows={7}
            placeholder="Paste forwarded WhatsApp messages, SMS alerts, LinkedIn posts, recruiter emails, or campus circular text here..."
            value={formData.text}
            onChange={handleInputChange}
          ></textarea>
        </div>

        {/* Supplementary Fields */}
        <div className="supplementary-fields-container">
          <div className="supplementary-title">
            <span>Additional Contact & Verification Information (Optional)</span>
          </div>

          <div className="form-grid-2">
            <div className="form-group">
              <label className="form-label">
                Company Name <span className="form-label-optional">(Optional)</span>
              </label>
              <div className="input-with-icon">
                <Building size={16} className="field-icon" />
                <input
                  type="text"
                  name="company"
                  placeholder="e.g. Tata Consultancy Services, GVPCEW"
                  className="form-input has-icon"
                  value={formData.company}
                  onChange={handleInputChange}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">
                Opportunity URL <span className="form-label-optional">(Optional)</span>
              </label>
              <div className="input-with-icon">
                <LinkIcon size={16} className="field-icon" />
                <input
                  type="url"
                  name="url"
                  placeholder="https://..."
                  className="form-input has-icon"
                  value={formData.url}
                  onChange={handleInputChange}
                />
              </div>
            </div>
          </div>

          <div className="form-grid-3">
            <div className="form-group">
              <label className="form-label">
                Recruiter Name <span className="form-label-optional">(Optional)</span>
              </label>
              <div className="input-with-icon">
                <User size={16} className="field-icon" />
                <input
                  type="text"
                  name="recruiter"
                  placeholder="e.g. Ramesh Kumar"
                  className="form-input has-icon"
                  value={formData.recruiter}
                  onChange={handleInputChange}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">
                Recruiter Email <span className="form-label-optional">(Optional)</span>
              </label>
              <div className="input-with-icon">
                <Mail size={16} className="field-icon" />
                <input
                  type="email"
                  name="email"
                  placeholder="e.g. contact@domain.com"
                  className="form-input has-icon"
                  value={formData.email}
                  onChange={handleInputChange}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">
                Recruiter Phone <span className="form-label-optional">(Optional)</span>
              </label>
              <div className="input-with-icon">
                <Phone size={16} className="field-icon" />
                <input
                  type="tel"
                  name="phone"
                  placeholder="e.g. +91 98765 43210"
                  className="form-input has-icon"
                  value={formData.phone}
                  onChange={handleInputChange}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          className="btn-primary-action"
          disabled={loading}
        >
          {loading ? (
            <div className="btn-loading-state">
              <div className="spinner-modern"></div>
              <span>Executing 5-Pillar Verification...</span>
            </div>
          ) : (
            <div className="btn-normal-state">
              <Play size={18} fill="currentColor" />
              <span>VERIFY OPPORTUNITY</span>
            </div>
          )}
        </button>
      </form>
    </div>
  );
}
