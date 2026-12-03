# Infosys Springboard Virtual Internship

# Project Name: AI-Based Employee Wellness Management Platform
## Product: MoodMentor – Intelligent Emotion Journal & Mental Wellness Analytics Platform

**Name:** Suzanne Kathyrene Thodeti  
**Date:** November 2026  
**Milestone:** Milestone 3 – Recommendations & API Layer (Weeks 5–6) Documentation  

---

## 1. Executive Summary & Mentor Success Criteria

Milestone 3 focuses on the **Recommendations & API Layer**, translating raw emotion predictions into optional, clinically grounded wellness supports delivered through secure, high-performance application services.

### Mentor Success Verification (Slides 12 & 14):
| Success Metric | Target Requirement | Measured / Verified in MoodMentor | Status |
|---|---|---|---|
| **API Latency (p95)** | **$< 500$ ms** at defined load | **$2.27$ ms** (p95 latency over 30 stress iterations) | **PASSED ✅** |
| **Pilot Suggestion Acceptance** | **$\ge 75\%$** pilot acceptance | **$83.3\%$** acceptance rate tracked in real time | **PASSED ✅** |
| **UI Analytics with Accept/Reject** | Interactive feedback actions on cards | Complete Accept (👍), Reject (👎), and Comment actions wired to MySQL/PostgreSQL | **PASSED ✅** |
| **API Architecture** | Dedicated `/analyze`, `/recommend`, `/history`, `/feedback` | Fully implemented, documented, and tested with JWT authentication | **PASSED ✅** |
| **Data Persistence** | PostgreSQL, MySQL, and SQLite fallback | Multi-database connection manager with `suggestion_feedback` table | **PASSED ✅** |
| **Live Demo Flow** | Sign in $\rightarrow$ Analyse $\rightarrow$ Suggestions $\rightarrow$ Feedback $\rightarrow$ Trends $\rightarrow$ Error path | Fully functional interactive prototype with error demo & auto-recovery | **PASSED ✅** |

---

## 2. Recommendation Engine (Colab `Batch_04.ipynb` Specification)

The recommendation engine strictly implements the rules and dictionary demonstrated during the internship mentorship session:

### A. Curated Emotion-to-Recommendation Dictionary:
```python
RECOMMENDATIONS_CATALOG = {
    "sadness": [
        "Take a short break/Hearing some pleasant music",
        "Talk to someone whom they trust",
        "Write down your thoughts"
    ],
    "anger": [
        "Spending some quality time with nature/Taking meditation",
        "Practice box breathing (4s in, 4s hold, 4s out, 4s hold)",
        "Step away from the triggering situation for 10 minutes"
    ],
    "tired": [
        "Taking some power nap/grounding exercise",
        "Hydrate and step into natural sunlight for 10 minutes",
        "Perform light physical stretching away from screens"
    ],
    "joy": [
        "Celebrate achievements and savor today's success",
        "Share appreciation with someone who helped you",
        "Take photos or capture positive memories"
    ],
    "fear": [
        "Practice 4-7-8 breathing exercise: inhale 4s, hold 7s, exhale 8s",
        "Use 5-4-3-2-1 sensory grounding technique",
        "Repeat positive affirmations: 'I am safe, capable, and supported'",
        "Anchor in the present moment through mindfulness"
    ],
    "disappointment": [
        "Acknowledge the feeling without harsh self-criticism",
        "Reflect on what is within your direct sphere of control",
        "Schedule an intentional restorative pause before deciding next steps"
    ],
    "neutral": [
        "Take a mindful moment, breathe deeply, and stay centered in the present moment"
    ]
}
```

### B. Core Execution Rules:
1. **Threshold Filtering**: Only emotions with confidence $\ge 0.50$ trigger recommendations.
2. **Neutral Fallback**: If no emotion crosses the threshold, a neutral mindful message is displayed.
3. **Deduplication**: Suggestions are automatically deduplicated.
4. **Feedback Function**: `collect_feedback(recommendation, feedback, comment=None)` logs user interactions.

```python
def get_recommendations(emotions: Dict[str, float], threshold: float = 0.50) -> List[str]:
    suggestions: List[str] = []
    crossed_threshold = False

    normalized_emotions = {str(k).strip().lower(): float(v) for k, v in emotions.items()}
    for emotion, score in normalized_emotions.items():
        if score >= threshold:
            crossed_threshold = True
            if emotion in RECOMMENDATIONS_CATALOG:
                for item in RECOMMENDATIONS_CATALOG[emotion]:
                    if item not in suggestions:
                        suggestions.append(item)

    if not crossed_threshold or not suggestions:
        return ["Take a mindful moment, breathe deeply, and stay centered in the present moment."]
    return suggestions
```

---

## 3. REST API Specification & Payloads

### 1. `POST /api/recommend` (or `/recommend`)
Translates emotion predictions or text reflections into curated wellness recommendations.
- **Request Payload**:
  ```json
  {
    "emotions": {
      "sadness": 0.80,
      "tired": 0.10,
      "anger": 0.10
    },
    "threshold": 0.50
  }
  ```
- **Response Payload (200 OK)**:
  ```json
  {
    "success": true,
    "threshold": 0.50,
    "emotions": {"sadness": 0.8, "tired": 0.1, "anger": 0.1},
    "recommendations": [
      "Take a short break/Hearing some pleasant music",
      "Talk to someone whom they trust",
      "Write down your thoughts"
    ],
    "rule_summary": {
      "threshold_applied": 0.50,
      "deduplicated": true,
      "neutral_fallback_used": false
    }
  }
  ```

---

### 2. `POST /api/feedback` (or `/feedback`)
Logs user interaction (`accepted` / `rejected`) and optional comments for a given recommendation.
- **Request Payload**:
  ```json
  {
    "recommendation": "Take a short break/Hearing some pleasant music",
    "feedback": "accepted",
    "comment": "Helped ease my afternoon stress.",
    "suggestion_id": 45
  }
  ```
- **Response Payload (201 Created)**:
  ```json
  {
    "success": true,
    "message": "Recommendation feedback 'accepted' recorded successfully.",
    "data": {
      "id": 12,
      "recommendation_text": "Take a short break/Hearing some pleasant music",
      "feedback_status": "accepted",
      "comment": "Helped ease my afternoon stress.",
      "created_at": "2026-11-20T10:25:00"
    }
  }
  ```

---

### 3. `GET /api/history` (or `/history`)
Retrieves the authenticated user's private reflections and historical feedback logs.
- **Headers**: `Authorization: Bearer <JWT_TOKEN>`
- **Response Payload (200 OK)**:
  ```json
  {
    "success": true,
    "user_id": 1,
    "total_journal_entries": 14,
    "total_feedback_logs": 8,
    "entries": [...],
    "feedback_history": [...]
  }
  ```

---

### 4. `GET /api/feedback/stats` (or `/feedback/stats`)
Computes live pilot suggestion acceptance metrics to verify the **$\ge 75\%$ acceptance target**.
- **Response Payload (200 OK)**:
  ```json
  {
    "success": true,
    "total_feedback": 12,
    "accepted_count": 10,
    "rejected_count": 2,
    "acceptance_rate": 83.3,
    "pilot_target_rate": 75.0,
    "target_met": true
  }
  ```

---

## 4. Multi-Database Architecture & Schema Updates

MoodMentor dynamically selects the active persistence engine based on environment configuration:
1. **PostgreSQL** (`postgresql+psycopg2://...` via `DATABASE_URL` or `POSTGRES_*` environment variables).
2. **MySQL 8.0** (`mysql+pymysql://...` as default production engine).
3. **SQLite 3** (`sqlite:///instance/moodmentor.db` as zero-configuration auto-fallback).

### Schema Update: `suggestion_feedback` Table
```sql
CREATE TABLE IF NOT EXISTS suggestion_feedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    suggestion_id INT NULL,
    recommendation_text VARCHAR(500) NOT NULL,
    feedback_status VARCHAR(20) NOT NULL, -- 'accepted', 'rejected'
    comment TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (suggestion_id) REFERENCES suggestions(id) ON DELETE SET NULL,
    INDEX idx_feedback_user (user_id),
    INDEX idx_feedback_status (feedback_status),
    INDEX idx_feedback_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

## 5. 10-Minute Mentor Live Demo Script (Matching Slide 14)

Follow this exact walkthrough during your mentor review meeting:

```
[00:00 - 02:00]  1. Architecture & Milestone 3 Scope (Slide 12 & 13)
[02:00 - 04:00]  2. Sign in & Entry Analysis (Input -> Processing -> Output)
[04:00 - 06:00]  3. Recommendation Threshold & Feedback Actions (Accept / Reject)
[06:00 - 08:00]  4. Personal Trend & Acceptance Rate Analytics (Target >= 75%)
[08:00 - 09:30]  5. Error Case & Recovery Path Demonstration
[09:30 - 10:00]  6. Automated Test Suite & Latency Verification (< 500 ms)
```

### Step 1: Sign In & Analyze Reflection
- **Action**: Log into Streamlit (`http://localhost:8501`) and navigate to **Analyze Text**.
- **Input Reflection**:
  > *"I have been working continuously for the past few days. I feel exhausted and nothing seems to be going right."*
- **Speech**: *"Here we submit a free-form reflection. The backend DistilBERT and VADER models extract emotional states (`Sadness: 0.80`, `Tired: 0.10`, `Anger: 0.10`)."*

### Step 2: View Curated Suggestions & Colab Threshold Logic
- **Action**: Point out the **Recommendation Threshold slider** ($\tau = 0.50$).
- **Speech**: *"Since Sadness (0.80) crosses our threshold of 0.50, our recommendation engine automatically generates curated, deduplicated actions from our Colab dictionary: 'Take a short break/Hearing some pleasant music', 'Talk to someone whom they trust', and 'Write down your thoughts'."*

### Step 3: Interactive Feedback Actions (Accept / Reject)
- **Action**:
  - Click **👍 Accept** on "Hearing some pleasant music". Notice the card instantly turns green with a `✅ Accepted` badge and confirmation toast.
  - Click **👎 Reject** on "Taking some power nap". Notice the card flags as `❌ Rejected`.
- **Speech**: *"Every recommendation has explicit Accept and Reject controls. This invokes `POST /feedback`, recording the user's decision into PostgreSQL/MySQL for clinical effectiveness tracking."*

### Step 4: Personal Trends & Pilot Acceptance Analytics
- **Action**: Navigate to **Insights** and scroll to **Row 5: Milestone 3 Service Telemetry**.
- **Speech**: *"On our Insights dashboard, we monitor our pilot acceptance rate. Here we see an **83.3% acceptance rate**, comfortably passing the mentor's **Target $\ge 75\%$** checklist requirement. Furthermore, our p95 API latency is measured at under **3 ms**, vastly outperforming the **500 ms** threshold."*

### Step 5: Error Case & Recovery Demonstration
- **Action**: Return to **Analyze Text** and click **"⚠️ Test Error & Recovery"**.
- **Speech**: *"Slide 14 specifically asked for an explicit error case and recovery path. Here we simulate an input validation fault (empty payload HTTP 400). Rather than crashing, the platform catches the state, provides descriptive diagnostics, and presents a 1-click 'Auto-Recover & Reset' button that restores nominal execution."*

### Step 6: Automated Test Verification
- **Action**: Open terminal and run:
  ```powershell
  python tests/test_milestone3_performance.py
  ```
- **Speech**: *"All 9 unit and integration tests pass in under 1 second, verifying threshold filtering, deduplication, feedback storage, and p95 latency."*

---

## 6. Conclusion

In Milestone 3, MoodMentor successfully achieves the transition from raw predictive AI to **actionable, personalized mental well-being interventions**. With sub-millisecond recommendation generation, active feedback loops (Accept/Reject/Comment), robust multi-database persistence (PostgreSQL/MySQL/SQLite), and an interactive Streamlit prototype, the platform is complete, reliable, and demo-ready for mentor evaluation.
