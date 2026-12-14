# Quality, Limitations & Responsible-Use Guardrails Register

## 1. Non-Clinical Scope & Human Oversight
- **Not a Diagnostic Tool:** MoodMentor does **not** diagnose depression, anxiety disorders, PTSD, or any medical/clinical condition. Emotion labels are probabilistic text-classification outputs intended strictly for self-reflection and workplace wellness trends.
- **Urgent Safety Content Escalation:** Any input matching crisis or self-harm indicators (`moodmentor.safety.check_safety_escalation`) triggers an immediate, prominent human-support escalation card listing the **988 Suicide & Crisis Lifeline**, **Crisis Text Line (HOME to 741741)**, Workplace **EAP**, and **findahelpline.com**, rather than treating the entry as ordinary wellness journaling.

---

## 2. Handling Low Confidence & Calibration Limits
**Mentor Question:** *What should happen when model confidence is low?*

1. **Thresholding & Margin Inspection (`moodmentor.safety.assess_confidence`):**
   - If the top predicted emotion probability is **`< 0.55`**, or if the probability gap (margin) between the #1 and #2 classes is **`< 0.15`** while top confidence is `< 0.75`, MoodMentor marks `is_uncertain = True`.
2. **UI & Export Behavior:**
   - The UI displays an explicit **⚠️ Uncertain Emotion Inference** notice alerting the user that the text carries mixed, subtle, or ambiguous signals.
   - PDF/CSV exports tag such rows with `[UNCERTAIN]` / `Uncertain = Yes`.
3. **Recommendation Fallback (`moodmentor.recommender.get_recommendations`):**
   - When no emotion crosses the recommendation threshold ($\tau = 0.50$), the recommender suppresses emotion-specific prescriptions and returns a safe, general neutral grounding prompt.

---

## 3. Privacy, Consent, Opt-Out & Sensitive Data Deletion
**Mentor Question:** *What should happen when sensitive data is deleted?*

1. **Cascading Scrubbing on Entry Deletion (`DELETE /api/journal/<id>`):**
   - Deleting a reflection removes the row from `journal_entries` **and** explicitly purges linked records from `emotion_logs`, `emotion_results`, and `audit_trails` (`JournalService.delete_entry`), ensuring deleted sensitive journal text never persists in audit logs.
2. **Full Account Deletion (`DELETE /api/user/delete-account`):**
   - Requires password re-confirmation and executes `JournalService.delete_user_data(user_id)` before removing the user row—erasing records across all 6 relational entities (`users`, `journal_entries`, `suggestions`, `audit_trails`, `suggestion_feedback`, `summarized_reports`).
3. **Consent & Opt-Out (`consent_given`, `analytics_opt_out`):**
   - Users can disable `consent_given` in **My Profile** at any time; when disabled, `Analyze Text` runs in ephemeral memory and skips MySQL persistence (`auto_saved: false`).

---

## 4. Technical Quality, Train/Test Leakage Prevention & Known Limitations

| Area | Current Implementation & Metric | Known Limitation / Mitigation |
| :--- | :--- | :--- |
| **Train/Validation Leakage Prevention** | Training scripts (`scripts/train_ekman.py`) split GoEmotions datasets before training and evaluate strictly on held-out validation splits. | Pre-trained HF backbone (`bhadresh-savani/distilbert-base-uncased-emotion`) is trained on public English social/tweet text, so domain phrasing differences can affect calibration. |
| **Fine-Tuned Ekman Checkpoint (`models/ekman_distilbert/training_info.json`)** | 7-class checkpoint: Val Accuracy `0.58`, Val Macro-F1 `0.3351`, Val Loss `1.1702` over 2 epochs. | Class imbalance on rare emotions (e.g., *disgust*, *surprise*) depresses macro-F1; therefore production inference defaults to the balanced 6-class DistilBERT checkpoint + VADER + low-confidence uncertainty flag. |
| **Language & Sarcasm Coverage** | Designed for English reflective text up to 512 tokens (`1000` chars normalized). | Non-English text, heavy sarcasm, idioms, or >512-token essays may be truncated or miscalibrated; uncertainty badges advise user review. |
| **Telemetry & Pilot Satisfaction** | Admin acceptance tracking computes `(Accepted / Total Feedback) * 100`; Milestone 4 target is `>= 80%` pilot satisfaction and `500 entries < 2 min`. | Pilot acceptance reflects voluntary button clicks in test/pilot cohorts and should be re-measured continuously after external onboarding. |
