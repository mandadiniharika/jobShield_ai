"""JobShield AI Flask API with authentication, analysis history and verification endpoints."""
import json, os, sqlite3, secrets
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "jobshield.db"
import sys
if str(BASE_DIR) not in sys.path: sys.path.insert(0, str(BASE_DIR))
from analyzer import analyze_opportunity

load_dotenv(BASE_DIR / ".env")
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
if not os.getenv("FLASK_SECRET_KEY"):
    app.logger.warning("FLASK_SECRET_KEY is not set; sessions may reset when the service restarts.")
# Cross-origin cookie sessions: the frontend and API are hosted on different origins.
app.config.update(
    SESSION_COOKIE_NAME="jobshield_session",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,       # Render serves this API over HTTPS
    SESSION_COOKIE_SAMESITE="None", # Required for cross-site fetch requests
    SESSION_COOKIE_PATH="/",
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)

# Keep the exact production frontend origin and local development origins.
CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "https://jobshield-ai-2-gsou.onrender.com",
                "http://localhost:3000",
                "http://127.0.0.1:3000",
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "http://localhost:4173",
                "http://127.0.0.1:4173",
            ]
        }
    },
    supports_credentials=True,
    allow_headers=["Content-Type", "Authorization"],
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)

SAMPLE_CASES = {
    "tcs_codevita": {"title":"TCS CodeVita", "tag":"Competition example", "source":"WhatsApp / SMS", "company":"", "url":"https://campuscommune.tcsapps.com", "email":"", "phone":"", "recruiter":"", "text":"URGENT REQUIREMENT STEPS FROM TCS.\nRegister on Campus Commune.\nRegister for CodeVita."},
    "gpu_internship": {"title":"GPU Programming Virtual Internship", "tag":"Internship + fee", "source":"WhatsApp / SMS", "company":"GVPCEW", "url":"https://forms.easebuzz.in/register/CSCX14dj/gvpcew2026", "email":"", "phone":"", "recruiter":"CSC India Support", "text":"""Dear Students,\n\nThis is a very good opportunity to do a virtual internship on GPU Programming.\n\nOnly a limited number of seats are available.\n\nContent Provided by Johns Hopkins University, Maryland, USA.\n\nInternship Fee: Rs. 549/- for 4-Month Virtual Internship.\n\nRegistration Link:\nhttps://forms.easebuzz.in/register/CSCX14dj/gvpcew2026\n\nWhatsApp Group:\nhttps://chat.whatsapp.com/FsrVw2NtUbIBq48n9k3Wpe\n\nGVPCEW is pleased to introduce the Graphical Processing Unit (GPU) Programming offered by Johns Hopkins University as a Virtual Internship Program.\n\nCSC India will provide end-to-end support."""},
    "scam_job": {"title":"Job Opportunity with Multiple Risk Signals", "tag":"Risk-signal example", "source":"WhatsApp / SMS", "company":"Apex Global Tech", "url":"http://bit.ly/instant-data-entry-hiring", "email":"hr.apex.global@gmail.com", "phone":"+91 9876543210", "recruiter":"Pooja Verma", "text":"""URGENT REQUIREMENT: Earn ₹50,000 per month from home!\nNo interview required, 100% placement guaranteed.\nDaily payout. Immediate joining. Limited seats left!\nTo secure your offer letter and work kit, pay registration & processing fee of ₹1,499.\nSubmit your Aadhaar card, PAN card, and Bank account details to start immediately."""}
}

def db():
    conn=sqlite3.connect(DB_PATH); conn.row_factory=sqlite3.Row; return conn

def init_db():
    conn=db(); conn.executescript('''
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT NOT NULL UNIQUE,password_hash TEXT NOT NULL,created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS analyses(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,input_text TEXT NOT NULL,source TEXT,company TEXT,opportunity TEXT,risk_score INTEGER,risk_level TEXT,ml_probability REAL,result_json TEXT NOT NULL,created_at TEXT NOT NULL,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    '''); conn.commit(); conn.close()
init_db()

def current_user():
    uid=session.get('user_id')
    if not uid: return None
    conn=db(); row=conn.execute('SELECT id,name,email,created_at FROM users WHERE id=?',(uid,)).fetchone(); conn.close()
    return dict(row) if row else None

def login_required(fn):
    @wraps(fn)
    def wrapped(*args,**kwargs):
        user=current_user()
        if not user: return jsonify({'error':'Authentication required. Please log in.'}),401
        return fn(*args,**kwargs)
    return wrapped

def user_safe(row): return {'id':row['id'],'name':row['name'],'email':row['email'],'created_at':row['created_at']}

@app.get('/health')
@app.get('/api/health')
def health():
    try:
        from predictor import load_artifacts
        model, vectorizer = load_artifacts()
        model_available = model is not None and vectorizer is not None
    except Exception:
        model_available = False
    return jsonify({'status':'ok','service':'JobShield AI Backend','ml_model_available':model_available})

@app.get('/samples')
def samples():
    return jsonify(SAMPLE_CASES)