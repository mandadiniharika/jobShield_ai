"""Explainable rule-based risk engine for JobShield AI."""
from typing import Tuple, List, Dict, Any


def evaluate_rules(evidence: dict, web_verification: dict) -> Tuple[int, List[Dict[str, Any]], List[str]]:
    score=0; factors=[]; reasons=[]
    opp=evidence.get('opportunity_type','Other'); is_contest=opp in {'Competition / Contest','Hackathon'}; is_internship=opp=='Internship'; is_job=opp=='Job'
    def add(points, category, severity, title, description, reason):
        nonlocal score
        score += points
        factors.append({'category':category,'severity':severity,'title':title,'description':description,'contribution':points})
        reasons.append(reason)

    if evidence.get('fee_required'):
        amount=evidence.get('fee_amount','Amount unspecified'); typ=evidence.get('fee_type','Fee Required')
        if is_job: add(55,'Payment','CRITICAL',f'Employment Fee Requested ({typ}: {amount})','An upfront payment request for employment is a major warning sign.',f'CRITICAL RED FLAG: Job requires payment ({typ}: {amount}).')
        elif is_internship: add(45,'Payment','HIGH',f'Internship Fee Requested ({typ}: {amount})','An internship/program fee requires independent verification of what is actually being purchased.',f'Payment Required: {amount} ({typ}) is requested; verify the purpose before paying.')
        else: add(30,'Payment','HIGH',f'Payment Requested ({typ}: {amount})','An advance payment is requested.',f'Advance payment detected: {typ} of {amount}.')

    sensitive=evidence.get('sensitive_information_requests',[])
    credential_labels={'Card Details','Card CVV','Account Password','OTP (One-Time Password)','UPI / ATM PIN'}
    has_credentials=any(x in credential_labels for x in sensitive); has_banking=any('Bank Account' in x for x in sensitive); has_id=any('Aadhaar' in x or 'PAN' in x for x in sensitive)
    if has_credentials: add(65,'Security','CRITICAL','Sensitive Security Credentials Requested',f'Detected: {", ".join(sensitive)}.','CRITICAL SECURITY RISK: Never share OTPs, PINs, CVVs or passwords with recruiters.')
    if has_banking and not has_credentials: add(25,'Security','HIGH','Bank Account Details Requested','Banking details should only be provided through a trusted official onboarding process.', 'Bank details are requested before strong identity verification.')
    if has_id and not has_credentials: add(15,'Security','MEDIUM','Government Identity Documents Requested','Aadhaar/PAN requests should be handled cautiously and only after verifying the opportunity.',f'Sensitive identity documents requested: {", ".join(sensitive)}.')

    if evidence.get('guaranteed_job'): add(25,'Recruitment','HIGH','Unrealistic Placement Guarantee','Blanket job/placement guarantees are a warning sign.','Guaranteed job / 100% placement language detected.')

    email=evidence.get('email_verification', web_verification.get('email_verification','NOT PROVIDED'))
    if email=='MISMATCH': add(25,'Communication','HIGH','Recruiter Email Identity Mismatch',web_verification.get('email_details','Email does not correlate with the verified organization.'),'Recruiter email does not match the verified organization identity.')
    if web_verification.get('url_identity_verification')=='MISMATCH': add(20,'Verification','HIGH','Submitted Domain Mismatch',web_verification.get('url_identity_details','Submitted URL does not match verified organization domain.'),'Submitted opportunity domain does not match the verified organization domain.')
    if web_verification.get('url_verification')=='NOT FOUND': add(20,'Communication','HIGH','Dead or Missing Opportunity Link','Submitted URL returned 404.','Submitted opportunity URL returned 404 / was not found.')
    if evidence.get('communication_platform')=='WhatsApp' and evidence.get('fee_required'): add(15,'Communication','MEDIUM','WhatsApp-Coordinated Paid Opportunity','An informal communication channel is being used alongside a payment request.','WhatsApp communication is combined with a payment request.')

    urgency=evidence.get('urgency_indicators',[])
    if urgency:
        if evidence.get('fee_required'): add(20,'Urgency','HIGH','High-Pressure Payment Urgency',f'Pressure language: {", ".join(urgency)}.','Urgency language is combined with a payment request.')
        elif is_contest: add(3,'Urgency','LOW','Competition Timeline Notice',f'Time-bound language: {", ".join(urgency)}.','Contest deadline language detected; this can be normal for time-bound events.')
        else: add(10,'Urgency','MEDIUM','Application Urgency Phrases',f'Pressure language: {", ".join(urgency)}.','Urgency indicators are present and should be checked against the official source.')

    # Positive evidence reduces the rule signal, but never below zero.
    if web_verification.get('organization_verification')=='VERIFIED':
        score=max(0,score-15); factors.append({'category':'Verification','severity':'POSITIVE','title':'Organization Identity Verified','description':f"Public evidence supports {evidence.get('organization')}.",'contribution':-15}); reasons.append(f"Positive evidence: organization '{evidence.get('organization')}' has supporting public web identity.")
    if web_verification.get('opportunity_verification')=='VERIFIED':
        score=max(0,score-25); factors.append({'category':'Verification','severity':'POSITIVE','title':'Specific Opportunity Corroborated','description':f"Public evidence supports '{evidence.get('opportunity_name')}'.",'contribution':-25}); reasons.append(f"Positive evidence: '{evidence.get('opportunity_name')}' is independently corroborated online.")
    if web_verification.get('email_verification')=='VERIFIED':
        factors.append({'category':'Verification','severity':'POSITIVE','title':'Email Domain Matches','description':'Recruiter email matches the verified organization domain.','contribution':-5})
        score=max(0,score-5)
    return min(100,max(0,score)), factors, list(dict.fromkeys(reasons))
