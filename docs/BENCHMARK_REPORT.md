# MoodMentor Milestone 4 Benchmark Report

- **Status**: **PASSED** (Target: 500 entries in under 2 minutes / 120s)
- **Corpus Size**: 500 entries (`batch_size=32`)
- **Model**: `bhadresh-savani/distilbert-base-uncased-emotion` (Transformer loaded: `True`)
- **Model Initialization Time**: 37.056 s
- **Batch Processing Time (Preprocess + VADER + DistilBERT + Recommender + Guardrails)**: **12.023 s** (41.59 entries/sec)
- **Export Time (CSV + PDF)**: 0.017 s
- **Total End-to-End Wall Time**: **49.096 s**
- **Uncertain (Low-Confidence) Predictions Flagged**: 0 / 500

## Test Environment Setup
- **OS**: Windows 11 (AMD64)
- **Python**: 3.13.5
- **CPU Logical Cores**: 12

## Predicted Emotion Distribution
| Emotion | Count |
| :--- | ---: |
| Anger | 150 |
| Joy | 100 |
| Sadness | 100 |
| Fear | 50 |
| Love | 50 |
| Surprise | 50 |
