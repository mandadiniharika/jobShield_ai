"""JobShield AI Flask API with authentication, analysis history and verification endpoints."""

import json
import os
import sqlite3
import secrets
import sys

from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "jobshield.db"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from analyzer import analyze_opportunity


load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)

# Use a persistent secret in production.
# Set FLASK_SECRET_KEY in Render Environment Variables.
app.secret_key = os.getenv("FLASK_SECRET_KEY") or "jobshield-local-development-only-change-me"

if not os.getenv("FLASK_SECRET_KEY"):
    app.logger.warning(
        "FLASK_SECRET_KEY is not set; configure it in the Render environment."
    )

# Session cookie configuration for frontend and backend hosted on different origins.
app.config.update(
    SESSION_COOKIE_NAME="jobshield_session",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="None",
    SESSION_COOKIE_PATH="/",
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)

# CORS configuration
CORS(
    app,
    supports_credentials=True,
    origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "https://jobshield-ai-2-gsou.onrender.com",
    ],
)


# Sample opportunity cases
SAMPLE_CASES = {
    "tcs_codevita": {
        "title": "TCS CodeVita",
        "tag": "Competition example",
        "source": "WhatsApp / SMS",
        "company": "",
        "url": "https://campuscommune.tcsapps.com",
        "email": "",
        "phone": "",
        "recruiter": "",
        "text": "URGENT REQUIREMENT STEPS FROM TCS.\nRegister on Campus Commune.\nRegister for CodeVita."
    },

    "gpu_internship": {
        "title": "GPU Programming Virtual Internship",
        "tag": "Internship + fee",
        "source": "WhatsApp / SMS",
        "company": "GVPCEW",
        "url": "https://forms.easebuzz.in/register/CSCX14dj/gvpcew2026",
        "email": "",
        "phone": "",
        "recruiter": "CSC India Support",
        "text": """Dear Students,

This is a very good opportunity to do a virtual internship on GPU Programming.

Only a limited number of seats are available.

Content Provided by Johns Hopkins University, Maryland, USA.

Internship Fee: Rs. 549/- for 4-Month Virtual Internship.

Registration Link:
https://forms.easebuzz.in/register/CSCX14dj/gvpcew2026

WhatsApp Group:
https://chat.whatsapp.com/FsrVw2NtUbIBq48n9k3Wpe

GVPCEW is pleased to introduce the Graphical Processing Unit (GPU) Programming offered by Johns Hopkins University as a Virtual Internship Program.

CSC India will provide end-to-end support."""
    },

    "scam_job": {
        "title": "Job Opportunity with Multiple Risk Signals",
        "tag": "Risk-signal example",
        "source": "WhatsApp / SMS",
        "company": "Apex Global Tech",
        "url": "http://bit.ly/instant-data-entry-hiring",
        "email": "hr.apex.global@gmail.com",
        "phone": "+91 9876543210",
        "recruiter": "Pooja Verma",
        "text": """URGENT REQUIREMENT: Earn ₹50,000 per month from home!
No interview required, 100% placement guaranteed.
Daily payout. Immediate joining. Limited seats left!
To secure your offer letter and work kit, pay registration & processing fee of ₹1,499.
Submit your Aadhaar card, PAN card, and Bank account details to start immediately."""
    }
}


# Database connection
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Initialize database
def init_db():
    conn = db()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            input_text TEXT NOT NULL,
            source TEXT,
            company TEXT,
            opportunity TEXT,
            risk_score INTEGER,
            risk_level TEXT,
            ml_probability REAL,
            result_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    conn.close()


init_db()


# Get currently logged-in user
def current_user():
    uid = session.get("user_id")

    if not uid:
        return None

    conn = db()

    row = conn.execute(
        "SELECT id, name, email, created_at FROM users WHERE id=?",
        (uid,)
    ).fetchone()

    conn.close()

    return dict(row) if row else None


# Authentication decorator
def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        user = current_user()

        if not user:
            return jsonify({
                "error": "Authentication required. Please log in."
            }), 401

        return fn(*args, **kwargs)

    return wrapped


# Return safe user details
def user_safe(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "created_at": row["created_at"]
    }


# Health check
@app.get("/health")
@app.get("/api/health")
def health():
    try:
        from predictor import load_artifacts

        model, vectorizer = load_artifacts()

        model_available = model is not None and vectorizer is not None

    except Exception:
        model_available = False

    return jsonify({
        "status": "ok",
        "service": "JobShield AI Backend",
        "ml_model_available": model_available
    })


# Sample cases
@app.get("/samples")
@app.get("/api/samples")
def samples():
    return jsonify(SAMPLE_CASES)


# User registration
@app.post("/api/auth/register")
def register():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if len(name) < 2:
        return jsonify({"error": "Please enter your full name."}), 400

    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"error": "Please enter a valid email address."}), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters."
        }), 400

    conn = db()

    try:
        now = datetime.utcnow().isoformat(timespec="seconds")

        cur = conn.execute(
            """
            INSERT INTO users(name, email, password_hash, created_at)
            VALUES(?,?,?,?)
            """,
            (name, email, generate_password_hash(password), now)
        )

        conn.commit()
        uid = cur.lastrowid

    except sqlite3.IntegrityError:
        conn.close()

        return jsonify({
            "error": "An account with this email already exists."
        }), 409

    row = conn.execute(
        "SELECT id, name, email, created_at FROM users WHERE id=?",
        (uid,)
    ).fetchone()

    conn.close()

    session.permanent = True
    session["user_id"] = uid

    return jsonify({"user": user_safe(row)}), 201


# User login
@app.post("/api/auth/login")
def login():
    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    conn = db()

    row = conn.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    ).fetchone()

    conn.close()

    if not row or not check_password_hash(row["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    session.permanent = True
    session["user_id"] = row["id"]

    return jsonify({"user": user_safe(row)})


# User logout
@app.post("/api/auth/logout")
def logout():
    session.clear()

    return jsonify({
        "message": "Logged out successfully."
    })


# Check authentication status
@app.get("/api/auth/me")
def me():
    user = current_user()

    return jsonify({
        "authenticated": bool(user),
        "user": user
    })


# Get analysis history
@app.get("/api/history")
@login_required
def history():
    conn = db()

    rows = conn.execute(
        """
        SELECT id, company, opportunity, risk_score, risk_level,
               source, ml_probability, created_at
        FROM analyses
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT 100
        """,
        (session["user_id"],)
    ).fetchall()

    conn.close()

    return jsonify({
        "history": [dict(r) for r in rows]
    })


# Get individual analysis details
@app.get("/api/history/<int:analysis_id>")
@login_required
def history_detail(analysis_id):
    conn = db()

    row = conn.execute(
        """
        SELECT *
        FROM analyses
        WHERE id=? AND user_id=?
        """,
        (analysis_id, session["user_id"])
    ).fetchone()

    conn.close()

    if not row:
        return jsonify({"error": "Analysis not found."}), 404

    return jsonify(json.loads(row["result_json"]))


# Analytics dashboard
@app.get("/api/analytics")
@login_required
def analytics():
    """Private aggregate dashboard based only on the signed-in user's analyses."""

    conn = db()

    rows = conn.execute(
        """
        SELECT risk_score, risk_level, source, ml_probability,
               result_json, created_at
        FROM analyses
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT 500
        """,
        (session["user_id"],)
    ).fetchall()

    conn.close()

    total = len(rows)

    risk_counts = {
        "LOW RISK": 0,
        "SUSPICIOUS": 0,
        "HIGH RISK": 0,
        "INSUFFICIENT EVIDENCE": 0
    }

    source_counts = {}
    category_counts = {}

    avg_score = 0.0
    avg_ml = 0.0
    avg_conf = 0.0

    recent = []

    for row in rows:
        d = dict(row)

        risk_level = d.get("risk_level") or "LOW RISK"

        risk_counts[risk_level] = risk_counts.get(risk_level, 0) + 1

        src = d.get("source") or "Other"

        source_counts[src] = source_counts.get(src, 0) + 1

        avg_score += float(d.get("risk_score") or 0)
        avg_ml += float(d.get("ml_probability") or 0)

        try:
            result = json.loads(d.get("result_json") or "{}")

            avg_conf += float(result.get("evidence_confidence") or 0)

            for factor in result.get("rule_analysis", {}).get("factors", []):

                if factor.get("severity") == "POSITIVE":
                    continue

                category = factor.get("category", "Other")

                category_counts[category] = (
                    category_counts.get(category, 0) + 1
                )

        except Exception:
            pass

        if len(recent) < 8:
            recent.append({
                "risk_score": d.get("risk_score"),
                "risk_level": d.get("risk_level"),
                "source": src,
                "created_at": d.get("created_at")
            })

    return jsonify({
        "total_analyses": total,
        "average_risk_score": round(avg_score / total, 1) if total else 0,
        "average_ml_probability": round(avg_ml / total, 1) if total else 0,
        "average_evidence_confidence": round(avg_conf / total, 1) if total else 0,
        "risk_distribution": risk_counts,
        "source_distribution": source_counts,
        "risk_factor_distribution": dict(
            sorted(
                category_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )
        ),
        "recent": recent
    })


# Delete analysis history
@app.delete("/api/history/<int:analysis_id>")
@login_required
def delete_history(analysis_id):
    conn = db()

    cur = conn.execute(
        "DELETE FROM analyses WHERE id=? AND user_id=?",
        (analysis_id, session["user_id"])
    )

    conn.commit()
    conn.close()

    if cur.rowcount == 0:
        return jsonify({"error": "Analysis not found."}), 404

    return jsonify({
        "message": "Analysis deleted."
    })


# Update profile
@app.patch("/api/profile")
@login_required
def update_profile():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()

    if len(name) < 2:
        return jsonify({"error": "Please enter a valid name."}), 400

    conn = db()

    conn.execute(
        "UPDATE users SET name=? WHERE id=?",
        (name, session["user_id"])
    )

    conn.commit()

    row = conn.execute(
        "SELECT id, name, email, created_at FROM users WHERE id=?",
        (session["user_id"],)
    ).fetchone()

    conn.close()

    return jsonify({
        "user": user_safe(row)
    })


# Change password
@app.post("/api/profile/password")
@login_required
def change_password():
    data = request.get_json(silent=True) or {}

    old = str(data.get("old_password", ""))
    new = str(data.get("new_password", ""))

    conn = db()

    row = conn.execute(
        "SELECT password_hash FROM users WHERE id=?",
        (session["user_id"],)
    ).fetchone()

    if not row or not check_password_hash(row["password_hash"], old):
        conn.close()

        return jsonify({
            "error": "Current password is incorrect."
        }), 400

    if len(new) < 8:
        conn.close()

        return jsonify({
            "error": "New password must contain at least 8 characters."
        }), 400

    conn.execute(
        "UPDATE users SET password_hash=? WHERE id=?",
        (generate_password_hash(new), session["user_id"])
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Password updated successfully."
    })


# Verify opportunity
@app.post("/analyze")
@app.post("/api/analyze")
@login_required
def analyze():
    try:
        data = request.get_json(silent=True) or {}

        if len(str(data.get("text", ""))) > 30000:
            return jsonify({
                "error": "Opportunity text is too long. Please keep it below 30,000 characters."
            }), 400

        if not data.get("text") and not data.get("url") and not data.get("phone"):
            return jsonify({
                "error": "Please provide the opportunity text, a URL, or recruiter details."
            }), 400

        result = analyze_opportunity(data)

        conn = db()

        evidence = result.get("evidence", {})
        ml = result.get("ml_analysis", {})

        conn.execute(
            """
            INSERT INTO analyses(
                user_id, input_text, source, company, opportunity,
                risk_score, risk_level, ml_probability, result_json, created_at
            )
            VALUES(?,?,?,?,?,?,?,?,?,?)
            """,
            (
                session["user_id"],
                str(data.get("text", "")),
                data.get("source", "Other"),
                evidence.get("organization", ""),
                evidence.get("opportunity_name", ""),
                result.get("risk_score", 0),
                result.get("risk_level", "LOW RISK"),
                ml.get("fraud_probability", 0),
                json.dumps(result, ensure_ascii=False),
                datetime.utcnow().isoformat(timespec="seconds")
            )
        )

        conn.commit()
        conn.close()

        return jsonify(result)

    except Exception as e:
        app.logger.error("Analysis error", exc_info=True)

        return jsonify({
            "error": "An internal error occurred during analysis.",
            "details": str(e)
        }), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))

    debug = os.getenv(
        "FLASK_ENV", "development"
    ).lower() == "development"

    print(f"JobShield AI backend running at http://localhost:{port}")
    print(f"Model directory: {BASE_DIR / 'model'}")

    app.run(
        host="0.0.0.0",
        port=port,
        debug=debug
    )