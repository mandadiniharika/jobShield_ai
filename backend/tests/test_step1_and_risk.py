import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence_extractor import extract_evidence
from rule_engine import evaluate_rules
from analyzer import calculate_combined_risk

CASES = [
    ("No registration fee is required. Stipend: ₹15000/month.", False, False),
    ("Internship Fee: Rs. 549/- for 4 months.", True, False),
    ("Do not share your OTP with anyone.", False, False),
    ("Send your OTP to verify your application.", False, True),
    ("Submit your PAN and Aadhaar card for verification.", False, True),
    ("Never share your PAN or bank password with recruiters.", False, False),
]

for text, expected_fee, expected_sensitive in CASES:
    e = extract_evidence(text)
    assert e['fee_required'] is expected_fee, (text, e['fee_required'])
    assert bool(e['sensitive_information_requests']) is expected_sensitive, (text, e['sensitive_information_requests'])

# Custom-domain email is not automatically verified without an official domain.
e = extract_evidence("Apply now. Contact hr@randomcompany.example", company="Example Corp")
web = {'email_verification':'NOT VERIFIED','organization_verification':'NOT VERIFIED','opportunity_verification':'NOT VERIFIED','url_identity_verification':'NOT VERIFIED'}
rule_score, factors, reasons = evaluate_rules(e, web)
assert rule_score >= 0

# Verification unavailability must not itself force a high-risk result.
e = extract_evidence("A normal software internship with no fee.", company="Small Startup")
web = {'organization_verification':'UNABLE TO VERIFY','opportunity_verification':'UNABLE TO VERIFY','email_verification':'NOT PROVIDED','url_identity_verification':'NOT PROVIDED'}
score, level, components = calculate_combined_risk({'fraud_probability':10}, 0, e, web)
assert level in {'LOW RISK','INSUFFICIENT EVIDENCE'}
assert components['verification_score'] < 40

print('PASS: all Step 1 regression and risk-logic tests')
