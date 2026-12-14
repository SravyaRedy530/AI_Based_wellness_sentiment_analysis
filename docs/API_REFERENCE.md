# MoodMentor REST API & Python Package Reference

**Version:** 1.0.0  
**Base URL:** `http://127.0.0.1:5000` (and `/api` blueprint prefix)  
**Authentication:** JWT Bearer Token (`Authorization: Bearer <token>`)

> **Non-Clinical Boundary:** All predictions returned by this API are probabilistic emotional-tone estimates for self-reflection and wellness support only—not medical diagnoses or clinical assessments.

---

## 1. Authentication & Privacy Controls

### `POST /api/auth/register` (alias `POST /register`)
Registers a new user with salted `bcrypt` password hashing.
- **Request JSON:** `{ "full_name": "Sravya", "email": "user@example.com", "password": "Password123!" }`
- **Response (`201 Created`):** `{ "success": true, "data": { "user": {...}, "access_token": "<jwt>" } }`
- **Error (`400` / `409`):** Invalid email/password or duplicate account.

### `POST /api/auth/login` (alias `POST /login`)
Verifies credentials against `bcrypt` hash and returns JWT bearer token.

### `GET /api/user/profile` | `PUT /api/user/profile` (aliases `/profile`)
Retrieves or updates user profile, support style, theme, and **privacy consent controls**:
- **Consent Fields:**
  - `consent_given` (`bool`, default `true`): Controls whether analyzed text is persisted in MySQL `journal_entries`.
  - `analytics_opt_out` (`bool`, default `false`): Opts user out of aggregate anonymized telemetry.

### `DELETE /api/user/delete-account` (alias `DELETE /account`)
Requires password confirmation (`{ "password": "..." }`). Permanently purges user record and cascades deletion across `journal_entries`, `emotion_logs`, `emotion_results`, `suggestions`, `suggestion_feedback`, `audit_trails`, and `summarized_reports`.

---

## 2. Emotion Analysis, Safety & Recommendations

### `POST /api/emotion/analyze` (alias `POST /analyze`)
Runs text preprocessing, NLTK VADER polarity, DistilBERT emotion classification, contextual coping recommendations, calibration uncertainty checks, and urgent safety screening.
- **Request JSON:** `{ "text": "Your reflection here", "threshold": 0.50 }`
- **Response (`200 OK`):**
```json
{
  "success": true,
  "emotion": "Joy",
  "confidence": 0.998,
  "confidence_percentage": 99.8,
  "sentiment_label": "Positive",
  "sentiment_score": 0.74,
  "suggestions": ["Celebrate achievements and savor today's success"],
  "is_uncertain": false,
  "uncertainty": {
    "is_uncertain": false,
    "confidence_level": "High",
    "margin": 0.99,
    "threshold": 0.55
  },
  "safety_alert": {
    "escalation_required": false,
    "severity": "none",
    "resources": []
  },
  "disclaimer": "MoodMentor provides probabilistic emotional-tone analytics...",
  "consent_respected": true,
  "auto_saved": true
}
```
- **Error (`400 Bad Request`):** Empty or whitespace-only text returns `{ "success": false, "message": "Please enter some text to analyze." }`.

### `POST /api/emotion/recommend` (alias `POST /recommend`)
Computes deduplicated coping suggestions from an `{ "emotions": {...}, "threshold": 0.50 }` payload, falling back to a neutral grounding prompt if no emotion crosses threshold.

---

## 3. Journal CRUD, Search Filters & PDF/CSV Exports

### `GET /api/journal` (alias `GET /journal`)
Query parameters:
- `search`: Keyword across `title`, `content`, `tags`, and `primary_emotion`
- `emotion`: Exact emotion filter (`Joy`, `Fear`, `Sadness`, `Anger`, `Love`, `Surprise`, `Neutral`)
- `sentiment`: `positive` | `neutral` | `negative`
- `confidence`: `high` (`>= 0.75`) | `uncertain` (`< 0.55`)
- `start_date`, `end_date`: `YYYY-MM-DD`
- `sort_by`: `date_desc` | `date_asc`

### `DELETE /api/journal/<id>` (alias `DELETE /journal/<id>`)
Deletes the entry and **scrubs/removes linked records** in `emotion_logs`, `emotion_results`, and `audit_trails` so deleted sensitive text is never retained.

### `GET /api/journal/export/csv` (and `GET /export?format=csv`)
Streams CSV archive with columns `Date, Emotion, Sentiment, Journal, Confidence`.

### `GET /api/journal/export/pdf` (and `GET /export?format=pdf`)
Streams a formatted multi-page PDF 1.4 Wellness Report containing emotion summary counts, non-clinical notice, uncertainty tags, and entry logs.

---

## 4. Feedback & Admin Telemetry

- `POST /feedback` — Records `accepted` / `rejected` status and user comment.
- `GET /feedback/stats` — Computes acceptance rate `(Accepted / Total Feedback) * 100`.
- `GET /api/analytics/admin` — Returns total registered users, active users, total analyses, recommendation acceptance rate, API latency, recent audit trails, and feedback archive.

---

## 5. Python Library & CLI Quick Reference

```bash
# Install package in a clean virtual environment
pip install -e .

# Analyze single reflection (with optional --json-output or --fast)
moodmentor analyze "I am proud of finishing our milestone tests!"

# Analyze .txt or .csv corpus and generate CSV + PDF reports
moodmentor batch data/sample_corpus.csv --csv-out report.csv --pdf-out report.pdf

# Run 500-entry throughput benchmark
moodmentor benchmark --n 500 --batch-size 32 --md-out docs/BENCHMARK_REPORT.md
```

```python
from moodmentor import analyze_text, analyze_corpus, generate_pdf_report

result = analyze_text("Feeling nervous before tomorrow's review.")
print(result["emotion"], result["is_uncertain"], result["recommendations"])
```
