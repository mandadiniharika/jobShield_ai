# JobShield AI

AI-Based Job & Internship Opportunity Verification System.

## Features
- Secure registration/login with SQLite and hashed passwords
- Private verification history per user
- Dark/light responsive UI
- Organization / platform / opportunity separation
- Payment vs compensation extraction
- Explainable rule-based risk engine
- TF-IDF + Logistic Regression fraud-content signal
- Public web verification with explicit `VERIFIED`, `NOT FOUND`, `NOT VERIFIED`, `MISMATCH`, `UNABLE TO VERIFY`, `NOT PROVIDED`, and `NOT APPLICABLE` states
- Grounded Gemini explanation with deterministic fallback
- Phone-call, WhatsApp/SMS, email, LinkedIn, job portal and website input support

## Refreshed interface

The frontend now opens in a clean light theme with a navy/blue and teal palette, improved card and form styling, responsive spacing, and a compact three-step guide. The core verification flow stays on the dashboard page: enter an opportunity, watch the screening progress, then review the risk score, evidence, verification checks, ML signal, explanation, and recommended action below the form. Existing backend endpoints and verification logic are unchanged.

## Run on Windows

### Backend
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python train_model.py   # only if model files are missing
python app.py
```

### Frontend
Open a second terminal:
```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

You can also run `run_project.bat` from the project root.

## Environment
`backend/.env`:
```text
GEMINI_API_KEY=your_key_here
FLASK_SECRET_KEY=your_local_secret
PORT=5000
FLASK_ENV=development
```
Gemini is optional. If unavailable, the application uses a deterministic evidence-grounded explanation.

## ML artifacts
The supplied project includes:
- `backend/model/fraud_model.pkl`
- `backend/model/vectorizer.pkl`

`predictor.py` also checks compatible fallback model locations.

## Important verification semantics
- `UNABLE TO VERIFY` means the verification service could not complete the check. It is not evidence of fraud.
- `NOT FOUND` means a completed search did not find a matching public record.
- `NOT VERIFIED` means available evidence is insufficient to establish the claim.
- A platform such as WhatsApp or Easebuzz is not automatically treated as the employer.
- A fee is a risk signal; the system does not automatically equate every educational/training fee with fraud.
- ML probability is a fraud-class model probability, not the probability that an opportunity is a scam.


## Upgrade: Reviewer-Ready Risk & Analytics

This version adds the following improvements:

- Context-aware fee detection: `No registration fee` and similar negations are not treated as payments.
- Context-aware sensitive-data detection: safety statements such as `Do not share your OTP` are not classified as requests.
- Expanded detection for PAN, Aadhaar, bank account/IFSC, OTP, UPI/ATM PIN, CVV, passwords and card details.
- Clear separation of compensation/stipend from fees.
- Stricter organization-domain verification.
- Specific opportunity verification requires stronger organization + opportunity evidence.
- Custom email domains are not automatically marked verified unless they match an independently verified organization domain.
- URL reachability is separated from URL/domain identity. HTTP 200 alone does not mean an organization is legitimate.
- Combined risk score uses 40% rule engine, 30% ML signal and 30% verification signal.
- Separate evidence-confidence score.
- `INSUFFICIENT EVIDENCE` state for cases where there is not enough evidence for a confident legitimacy assessment.
- Explainable `Why this score?` breakdown on the result page.
- Recommended action shown separately from the risk score.
- New **Verification Analytics** dashboard for saved analyses, including risk distribution, average risk, ML signal, evidence confidence, source distribution and recurring risk categories.
- Backend regression tests for the most important extraction and scoring cases.

### Analytics Dashboard

The Analytics page is intentionally separate from individual screening results. Individual results remain focused on one opportunity; Analytics summarizes the user's saved screening history.

### Testing

Run the backend regression tests from the backend directory:

```bash
python tests/test_step1_and_risk.py
```

The frontend should be installed with `npm install` and started with `npm run dev`.


## Windows startup

1. Open PowerShell in `backend` and activate your Python virtual environment.
2. Run `pip install -r requirements.txt`.
3. Run `python app.py`.
4. Open a second PowerShell in `frontend`.
5. Run `npm install`.
6. Run `npm start` (Vite starts the frontend).
7. Open the displayed frontend URL, register/login, and verify an opportunity.

For the most reliable session-cookie behavior, use the same `localhost` hostname for the frontend and backend during development. The backend also accepts 127.0.0.1 origins on ports 3000, 5173 and 4173.

## Guided multi-page interface

The frontend is organized into separate workspace views so the user can follow the verification process step by step:

1. **Dashboard** — overview of the workflow and shortcuts to the main sections.
2. **Verify** — enter the job or internship details and submit them for screening.
3. **Results** — review the risk score, evidence, web verification, ML signal, explanation, and student checklist after a screening completes. Results opened from History also appear here.
4. **Analytics** — view aggregate screening insights.
5. **History** — revisit or delete saved analyses.
6. **Profile** — manage account details and password.

The redesign changes the frontend presentation and navigation. It retains the existing Flask API, verification pipeline, model files, and data files.

### Run locally

Start the backend in one terminal from `backend` (create and activate a virtual environment and install `requirements.txt` first if needed):

```powershell
python app.py
```

Start the frontend in another terminal from `frontend`:

```powershell
npm install
npm run dev
```
