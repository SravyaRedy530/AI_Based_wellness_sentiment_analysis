# MoodMentor Setup, Configuration & Deployment Guide

## 1. Prerequisites
- Python **3.10 – 3.13**
- MySQL **8.0+** *(optional: MoodMentor automatically falls back to local SQLite at `instance/moodmentor.db` if MySQL is unreachable and `USE_SQLITE_FALLBACK=True`)*
- `pip` / `venv`

---

## 2. Fresh Environment Installation

```bash
# 1. Clone the repository
git clone https://github.com/SravyaRedy530/AI_Based_wellness_sentiment_analysis.git
cd AI_Based_wellness_sentiment_analysis

# 2. Create and activate virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

# 3. Install dependencies and the moodmentor CLI/library
pip install -r requirements.txt
pip install -e . --no-build-isolation --no-deps
```

Verify installation:
```bash
moodmentor --help
moodmentor info
```

---

## 3. Environment Variables (`.env`)

Copy `.env.example` to `.env` and configure values as needed:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SECRET_KEY` | `moodmentor-default-secret-key-2026` | Flask session secret (change in production) |
| `JWT_SECRET_KEY` | `moodmentor-jwt-super-secret-key-2026` | Signing key for JWT bearer tokens |
| `DB_HOST` | `localhost` | MySQL host |
| `DB_PORT` | `3306` | MySQL port |
| `DB_USER` | `root` | MySQL username |
| `DB_PASSWORD` | *(empty)* | MySQL password |
| `DB_NAME` | `moodmentor_db` | MySQL database name |
| `USE_SQLITE_FALLBACK` | `True` | Fall back to `instance/moodmentor.db` if MySQL is offline |
| `HF_EMOTION_MODEL` | `bhadresh-savani/distilbert-base-uncased-emotion` | HuggingFace classifier model ID |
| `FLASK_HOST` | `0.0.0.0` | Flask bind address |
| `FLASK_PORT` | `5000` | Flask API port |
| `API_BASE_URL` | `http://127.0.0.1:5000/api` | API base URL used by Streamlit frontend |
| `STREAMLIT_PORT` | `8501` | Streamlit UI port |

---

## 4. Database Initialization (MySQL)

```bash
mysql -u root -p < database/schema.sql
```
*(SQLAlchemy also runs idempotent schema initialization and column checks automatically on backend startup.)*

---

## 5. Running the Full Stack

### Option A: Unified Launcher
```bash
python run.py
```

### Option B: Separate Processes (Recommended for Demos & Production)
**Terminal 1 – Backend REST API (`http://127.0.0.1:5000`)**:
```bash
python backend/app.py
```
**Terminal 2 – User Streamlit App (`http://localhost:8501`)**:
```bash
streamlit run frontend/app.py
```
**Terminal 3 – Separate Admin Dashboard (`http://localhost:8502`, optional)**:
```bash
streamlit run frontend/admin_app.py --server.port 8502
```

---

## 6. Production Deployment Notes
1. Replace `SECRET_KEY` and `JWT_SECRET_KEY` with cryptographically random secrets.
2. Disable Flask debug mode (`FLASK_DEBUG=False`) and serve Flask behind **Waitress** (Windows) or **Gunicorn** (Linux) with TLS termination (Nginx/Caddy).
3. Restrict CORS origins to trusted frontend domains and enforce HTTPS for all JWT traffic.
4. Keep HuggingFace model caches pre-warmed on disk (`HF_HOME`) so worker startups do not download weights on request paths.
