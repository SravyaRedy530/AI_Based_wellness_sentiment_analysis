# MoodMentor Milestone 4 Demo Walkthrough & Review Script

*(Structured for the 25-minute mentor review: 5 min Architecture + 10 min Live Demo + 5 min Tests/Metrics/Limitations + 5 min Discussion)*

---

## Part 1: Architecture Explanation (5 Minutes)
1. **Show Data Flow Diagram (README / Slide 04):**
   `Input (.txt / .csv / API / UI)` -> `Preprocess + VADER` -> `DistilBERT Emotion Engine` -> `Recommender + Guardrails + MySQL/API` -> `Trend UI + CSV/PDF Reports`
2. **Highlight Clean Module Boundaries:**
   - `moodmentor/` — Installable Python package & CLI (`preprocessor.py`, `analyzer.py`, `recommender.py`, `safety.py`, `exporter.py`, `benchmark.py`, `cli.py`).
   - `backend/` — Flask MVC REST API (`controllers/`, `services/`, `models/`).
   - `frontend/` — Streamlit Employee Portal + Separate Admin Dashboard (`admin_app.py`).

---

## Part 2: Live End-to-End Demo (10 Minutes)

### Step A: Fresh CLI Install & Corpus Analysis
```bash
pip install -e . --no-build-isolation --no-deps
moodmentor --help
moodmentor batch data/sample_corpus.csv --csv-out demo_out.csv --pdf-out demo_out.pdf
```
- **State clearly:**
  - *Input:* 8 reflection rows from `data/sample_corpus.csv` (`date, text`).
  - *Processing:* URL/whitespace normalization -> NLTK VADER polarity -> DistilBERT 6-class inference -> Confidence & safety checks -> Thresholded coping suggestions.
  - *Output:* `demo_out.csv` and multi-page `demo_out.pdf` report.

### Step B: Error Case & Recovery Path
```bash
moodmentor analyze "   "
```
- **Error:** Exits cleanly with `Error [HTTP 400 / Invalid Input]: Reflection text cannot be empty.` and prints explicit `Recovery:` command.
- **In Streamlit UI (`http://localhost:8501` -> Analyze Text):** Click **`⚠️ Test Error & Recovery`** to demonstrate `HTTP 400` validation boundary and **`🔄 Recover & Clear Error State`** button.

### Step C: Web UI Walkthrough
1. **Analyze Text:** Test a joyful reflection -> show Emotion Card, VADER Sentiment, Confidence bar, auto-save confirmation, and Accept/Reject feedback.
2. **Safety & Uncertainty Demo:** Test a mixed/ambiguous sentence (triggers low-confidence warning) and show non-clinical disclaimer.
3. **My Journal:** Filter by Keyword + Emotion + Sentiment + Confidence + Date Range, then click **`📄 Download Wellness PDF`** and **`📥 Download Journal CSV`**.
4. **My Profile:** Show Privacy Consent & Telemetry Opt-Out checkboxes and sensitive account deletion guardrail.
5. **Separate Admin Dashboard:** Open via **`🛡️ Open Separate Admin Dashboard`** -> review user KPIs, Acceptance Rate formula, API latency, Audit Trails Ledger, and Milestone 4 Calibration/Guardrail cards.

---

## Part 3: Tests, Benchmark & Discussion (10 Minutes)
1. Show `docs/BENCHMARK_REPORT.md` proving **500 entries processed in under 2 minutes**.
2. Show `tests/test_milestone4_e2e.py` passing output covering CLI, API, PDF/CSV exports, consent opt-out, low-confidence flags, safety escalation, and deletion scrubbing.
3. **Discussion Points:**
   - *When sensitive data is deleted:* `DELETE /api/journal/<id>` scrubs linked `audit_trails`, `emotion_logs`, and `emotion_results` immediately so no private reflection text lingers in logs.
   - *When model confidence is low:* `assess_confidence()` sets `is_uncertain=True` (`<55%` score or `<15%` class margin), surfaces a tentative UI warning, tags reports `[UNCERTAIN]`, and falls back to neutral grounding rather than overconfident prescriptions.
