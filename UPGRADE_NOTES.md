# JobShield AI — Reviewer-Ready Upgrade

## Included

### Logic
- Context-aware fee/payment extraction
- Negation handling for fees and sensitive-information statements
- Expanded PAN/Aadhaar/banking/credential request detection
- Compensation vs payment separation
- Stricter organization and opportunity web corroboration
- URL reachability separated from organization-domain identity
- Custom email domain verification requires identity correlation
- 40/30/30 rule/ML/verification risk composition
- Evidence-confidence score
- Insufficient-evidence outcome

### Presentation
- Individual result now shows evidence confidence
- Recommended action is separated from risk score
- `Why this score?` displays rule, ML and verification components
- Verification panel includes submitted-domain identity
- New Analytics dashboard in the top navigation

### Analytics dashboard
- Total saved analyses
- Average risk score
- Average ML fraud-class signal
- Average evidence confidence
- Risk-level distribution
- Source distribution
- Risk-category distribution
- Recent screening activity

### Tests
`backend/tests/test_step1_and_risk.py` covers fee negation, sensitive-data negation, credential requests, custom-domain handling and unavailable-verification behavior.
