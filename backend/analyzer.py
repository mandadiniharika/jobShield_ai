"""
JobShield AI - Master Opportunity Analyzer
Coordinates Evidence Extraction, ML Classification, Public Web Verification,
Rule-Based Risk Calculation, and Evidence-Grounded AI Explanation.
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv

from evidence_extractor import extract_evidence
from predictor import predict_fraud
from web_verifier import run_web_verification
from rule_engine import evaluate_rules

# Load environment variables from .env
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()


def calculate_verification_signal(evidence: dict, web: dict) -> float:
    """Convert verification outcomes into a risk signal. Unknown/unavailable evidence is not treated as fraud."""
    signals=[]
    org=web.get('organization_verification')
    opp=web.get('opportunity_verification')
    email=web.get('email_verification')
    url_id=web.get('url_identity_verification')
    for status, mapping in [
        (org, {'VERIFIED':5,'NOT VERIFIED':55,'NOT FOUND':65,'UNABLE TO VERIFY':25,'NOT PROVIDED':50}),
        (opp, {'VERIFIED':5,'NOT VERIFIED':55,'NOT FOUND':60,'UNABLE TO VERIFY':25,'NOT APPLICABLE':35,'NOT PROVIDED':50}),
        (email, {'VERIFIED':5,'MISMATCH':75,'NOT VERIFIED':45,'NOT PROVIDED':35}),
        (url_id, {'MATCH':5,'MISMATCH':75,'NOT VERIFIED':35,'NOT PROVIDED':35})
    ]:
        if status in mapping: signals.append(mapping[status])
    return round(sum(signals)/len(signals),2) if signals else 40.0


def calculate_evidence_confidence(evidence: dict, web: dict) -> int:
    """Confidence in the amount/quality of evidence, separate from fraud risk."""
    score=0
    if evidence.get('organization') and evidence.get('organization') != 'Not specified in text': score += 15
    if evidence.get('opportunity_name') and evidence.get('opportunity_name') != 'Opportunity Posting': score += 10
    if evidence.get('urls'): score += 10
    if evidence.get('emails'): score += 10
    if evidence.get('phone_numbers'): score += 5
    if web.get('organization_verification')=='VERIFIED': score += 20
    elif web.get('organization_verification') in {'NOT VERIFIED','NOT FOUND'}: score += 8
    if web.get('opportunity_verification')=='VERIFIED': score += 20
    elif web.get('opportunity_verification') in {'NOT VERIFIED','NOT FOUND'}: score += 5
    if web.get('url_verification')=='VERIFIED': score += 5
    return min(100,score)


def calculate_combined_risk(ml_result: dict, rule_score: int, evidence: dict, web_verification: dict) -> tuple[int, str, dict]:
    """Combine rules (40%), ML signal (30%) and verification signal (30%)."""
    ml_prob=float(ml_result.get('fraud_probability',0.0) or 0.0)
    verification_signal=calculate_verification_signal(evidence,web_verification)
    weighted=(0.40*rule_score)+(0.30*ml_prob)+(0.30*verification_signal)
    sensitive=bool(evidence.get('sensitive_information_requests'))
    fee=bool(evidence.get('fee_required'))
    if sensitive: weighted=max(weighted,75.0)
    if fee and evidence.get('opportunity_type')=='Job': weighted=max(weighted,68.0)
    elif fee and evidence.get('opportunity_type')=='Internship': weighted=max(weighted,45.0)
    if web_verification.get('organization_verification')=='VERIFIED' and web_verification.get('opportunity_verification')=='VERIFIED' and not fee and not sensitive:
        weighted=min(weighted,25.0)
    final=int(round(min(100,max(0,weighted))))
    confidence=calculate_evidence_confidence(evidence,web_verification)
    critical=sensitive or (fee and evidence.get('opportunity_type')=='Job')
    if confidence < 35 and final < 60 and not critical: level='INSUFFICIENT EVIDENCE'
    elif final <= 29: level='LOW RISK'
    elif final <= 59: level='SUSPICIOUS'
    else: level='HIGH RISK'
    components={'rule_score':round(rule_score,2),'ml_score':round(ml_prob,2),'verification_score':verification_signal,'weights':{'rules':40,'ml':30,'verification':30},'evidence_confidence':confidence}
    return final,level,components

def generate_ai_explanation(evidence: dict, web: dict, ml: dict, rule_score: int, final_score: int, level: str, reasons: list) -> str:
    """
    Generates a concise, evidence-grounded explanation.
    Uses Google Gemini API if GEMINI_API_KEY is configured;
    otherwise uses high-quality deterministic structured synthesis.
    """
    if GEMINI_API_KEY:
        try:
            from google import genai
            client = genai.Client(api_key=GEMINI_API_KEY)
            prompt = f"""
You are the security explanation engine for JobShield AI, a verification platform for student job & internship opportunities.
Generate a concise, objective evaluation of this opportunity based ONLY on the evidence collected below.

CRITICAL INSTRUCTIONS:
- Do NOT invent or hallucinate company information.
- Clearly distinguish between:
  1. Verified evidence
  2. Unverified claims
  3. Missing evidence
- Explain important risk indicators and positive verification evidence.
- State why the screening risk score ({final_score}/100, {level}) was produced.
- Provide 2-3 specific actionable verification steps for the student before they proceed.
- Do not declare anything definitively "fake" or "real" unless directly verified. Remind that "Not verified" does not automatically mean fake.

DATA COLLECTED:
Organization Claimed: {evidence.get('organization')}
Platform: {evidence.get('platform')}
Content Provider: {evidence.get('content_provider')}
Support Provider: {evidence.get('support_provider')}
Opportunity Title: {evidence.get('opportunity_name')}
Opportunity Type: {evidence.get('opportunity_type')}
Fee Required: {evidence.get('fee_required')} (Amount: {evidence.get('fee_amount')}, Type: {evidence.get('fee_type')})
Compensation: {evidence.get('compensation')}
Urgency Detected: {evidence.get('urgency_detected')} ({evidence.get('urgency_indicators')})
Guaranteed Job: {evidence.get('guaranteed_job')}
Sensitive Information Requests: {evidence.get('sensitive_information_requests')}
Communication Channel: {evidence.get('communication_platform')}
Registration Platform: {evidence.get('registration_platform')}

WEB VERIFICATION:
Organization Verification: {web.get('organization_verification')} ({web.get('organization_details')})
Official Website: {web.get('official_website')}
Opportunity Verification: {web.get('opportunity_verification')} ({web.get('opportunity_details')})
Email Domain Check: {web.get('email_verification')} ({web.get('email_details')})
DPIIT Status: {web.get('dpiit_verification')} ({web.get('dpiit_details')})

ML FRAUD-CONTENT ANALYSIS:
Fraud-class model probability: {ml.get('fraud_probability')}% ({ml.get('prediction')})

RULE-BASED REASONS:
{chr(10).join(['- ' + r for r in reasons])}
"""
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            print(f"Gemini API call bypassed/failed ({e}), using deterministic synthesis.")

    # High quality deterministic synthesis fallback
    lines = []
    lines.append(f"### Screening Assessment ({level} — Score {final_score}/100)\n")

    # 1. Verified Evidence
    lines.append("**1. Verified Evidence:**")
    verified_points = []
    if web.get("organization_verification") == "VERIFIED":
        verified_points.append(f"- **Organization Verified:** {evidence.get('organization')} has supporting public web evidence (official website: {web.get('official_website') or 'identified'}).")
    elif web.get("organization_verification") == "UNABLE TO VERIFY":
        verified_points.append("- **Web verification unavailable:** The public verification service could not complete the organization check. This is not evidence that the organization is fake.")
    elif web.get("organization_verification") in {"NOT FOUND", "NOT VERIFIED"}:
        verified_points.append(f"- **Organization not independently confirmed:** The available public search did not provide sufficient evidence to confirm '{evidence.get('organization')}'.")
    if web.get("opportunity_verification") == "VERIFIED":
        verified_points.append(f"- **Specific Opportunity Documented:** '{evidence.get('opportunity_name')}' was located in public academic/corporate records.")
    if web.get("email_verification") == "VERIFIED":
        verified_points.append(f"- **Email Domain Valid:** Contact address matches verified organizational domain.")
    if not verified_points:
        verified_points.append("- No conclusive external verification evidence was available for the submitted claims.")
    lines.extend(verified_points)
    lines.append("")

    # 2. Risk Indicators & Unverified Claims
    lines.append("**2. Key Risk Indicators & Unverified Claims:**")
    risk_points = []
    if evidence.get("fee_required"):
        risk_points.append(f"- **Payment Requested:** The submission requests {evidence.get('fee_amount')} ({evidence.get('fee_type')}). Verify whether this is an educational/training service or a conventional employment/internship arrangement before paying.")
    if evidence.get("sensitive_information_requests"):
        risk_points.append(f"- **Sensitive Data Solicitation:** Detected requests for {', '.join(evidence.get('sensitive_information_requests'))}.")
    if evidence.get("guaranteed_job"):
        risk_points.append("- **Unrealistic Guarantee:** Job guarantee advertised without competitive evaluation.")
    if evidence.get("urgency_detected"):
        risk_points.append(f"- **Urgency Pressure:** Urgency language observed ({', '.join(evidence.get('urgency_indicators'))}).")
    if web.get("email_verification") == "MISMATCH":
        risk_points.append("- **Email Identity Mismatch:** Recruiter uses generic free webmail (e.g. Gmail) instead of corporate domain.")
    if web.get("organization_verification") in {"NOT VERIFIED", "NOT FOUND"}:
        risk_points.append(f"- **Organization not independently confirmed:** '{evidence.get('organization')}' was not conclusively established from the available public search evidence.")
    elif web.get("organization_verification") == "UNABLE TO VERIFY":
        risk_points.append("- **Organization web check unavailable:** Public verification could not be completed, so this signal is inconclusive.")
    if not risk_points:
        risk_points.append("- No high-risk anomalies or payment demands were detected in the opportunity text.")
    lines.extend(risk_points)
    lines.append("")

    # 3. Missing Evidence
    lines.append("**3. Missing Evidence:**")
    missing = []
    if not evidence.get("emails"):
        missing.append("- No verifiable corporate email address was provided.")
    if not evidence.get("urls"):
        missing.append("- No official registration or corporate domain URL was submitted.")
    if web.get("opportunity_verification") in ["NOT VERIFIED", "NOT FOUND"]:
        missing.append(f"- Public documentation confirming the specific terms of '{evidence.get('opportunity_name')}' was not found in the completed search.")
    elif web.get("opportunity_verification") == "UNABLE TO VERIFY":
        missing.append("- Public opportunity verification could not be completed because the verification service was unavailable.")
    if not missing:
        missing.append("- Standard opportunity details and links were provided.")
    lines.extend(missing)
    lines.append("")

    # 4. Actionable Next Steps
    lines.append("**4. Recommended Actions for the Student:**")
    if evidence.get("fee_required"):
        lines.append("- **Do NOT transfer money:** Clarify directly with the institution whether this is an educational training workshop or a real internship.")
    lines.append("- Cross-verify this opportunity by visiting the organization's official website careers or events page directly (not via forwarded links).")
    lines.append("- If contacted via WhatsApp or phone call, ask for official communication from an `@organization.com` institutional email address.")

    return "\n".join(lines)


def analyze_opportunity(data: dict) -> dict:
    """
    Main entry point for analyzing a job or internship posting.
    Accepts:
    {
        "text": str,
        "source": str,
        "company": str (optional),
        "url": str (optional),
        "email": str (optional),
        "phone": str (optional),
        "recruiter": str (optional)
    }
    """
    text = data.get("text", "")
    source = data.get("source", "Other")
    company = data.get("company", "")
    url = data.get("url", "")
    email = data.get("email", "")
    phone = data.get("phone", "")
    recruiter = data.get("recruiter", "")

    # 1. Evidence Extraction
    evidence = extract_evidence(
        text=text,
        source=source,
        url=url,
        email=email,
        phone=phone,
        recruiter=recruiter,
        company=company
    )

    # 2. Public Web Verification
    web_verification = run_web_verification(evidence)

    # 3. ML Fraud-Content Analysis
    ml_analysis = predict_fraud(text)

    # 4. Rule-Based Evaluation
    rule_score, risk_factors, reasons = evaluate_rules(evidence, web_verification)

    # 5. Final Combined Risk Score
    risk_score, risk_level, risk_components = calculate_combined_risk(ml_analysis, rule_score, evidence, web_verification)

    # 6. AI Explanation (Gemini API or synthetic grounded engine)
    ai_explanation = generate_ai_explanation(
        evidence=evidence,
        web=web_verification,
        ml=ml_analysis,
        rule_score=rule_score,
        final_score=risk_score,
        level=risk_level,
        reasons=reasons
    )

    recommended_action = (
        "Do not pay or share sensitive credentials until independently verified." if risk_level == "HIGH RISK" else
        "Pause and independently verify the organization, opportunity and payment terms before proceeding." if risk_level == "SUSPICIOUS" else
        "Insufficient evidence for a confident legitimacy assessment. Verify through the organization's official channels." if risk_level == "INSUFFICIENT EVIDENCE" else
        "No major red flags were detected. Still confirm the opportunity through an official source before proceeding."
    )

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "evidence": evidence,
        "web_verification": web_verification,
        "ml_analysis": ml_analysis,
        "rule_analysis": {
            "score": rule_score,
            "factors": risk_factors
        },
        "risk_components": risk_components,
        "evidence_confidence": risk_components.get("evidence_confidence", 0),
        "recommended_action": recommended_action,
        "reasons": list(dict.fromkeys(reasons)),
        "ai_explanation": ai_explanation
    }
