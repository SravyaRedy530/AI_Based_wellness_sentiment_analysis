"""
Performance benchmark utility for MoodMentor Milestone 4.
Verifies the target: 500 entries processed in under 2 minutes (< 120s)
on a stated hardware and software configuration.
"""
import json
import os
import platform
import time
from collections import Counter
from typing import Any, Dict, List, Optional

from moodmentor.analyzer import MoodMentorEngine
from moodmentor.exporter import generate_csv_report, generate_pdf_report

SAMPLE_SEED_TEXTS: List[str] = [
    "I am thrilled and proud of how smoothly our project demo went today with the whole team.",
    "I feel anxious about tomorrow's deadline and worried I might overlook an important edge case.",
    "Lately I feel sad and drained because nothing seems to be moving forward despite my efforts.",
    "I am frustrated that our sprint feedback was ignored without any discussion in the meeting.",
    "Grateful for supportive teammates who stayed late to help debug the production database.",
    "Surprised by the sudden reorganization announcement; taking a moment to process the news.",
    "Reviewed my daily task checklist and attended the routine status standup.",
    "Feeling tired after back-to-back calls, need a short walk and some quiet rest.",
    "Excited to start experimenting with the new NLP evaluation notebook this afternoon.",
    "Mixed day: happy about finishing tests early, yet slightly stressed about tomorrow's review.",
]


def build_benchmark_corpus(n: int = 500) -> List[Dict[str, str]]:
    """Generates a deterministic, diverse corpus of n reflection entries."""
    return [
        {
            "index": str(i + 1),
            "date": f"2026-11-{(i % 28) + 1:02d}",
            "text": SAMPLE_SEED_TEXTS[i % len(SAMPLE_SEED_TEXTS)],
        }
        for i in range(n)
    ]


def run_benchmark(
    n_entries: int = 500,
    batch_size: int = 32,
    use_transformer: bool = True,
    output_json: Optional[str] = None,
    output_md: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Runs an end-to-end throughput benchmark over n_entries (default: 500)
    including preprocessing, VADER, DistilBERT, recommendations, safety checks, and CSV/PDF export.
    """
    corpus = build_benchmark_corpus(n_entries)
    engine = MoodMentorEngine(use_transformer=use_transformer)

    # Measure model warmup separately & end-to-end total
    init_start = time.perf_counter()
    engine._initialize()
    init_seconds = round(time.perf_counter() - init_start, 3)

    proc_start = time.perf_counter()
    results = engine.analyze_batch(corpus, threshold=0.50, batch_size=batch_size)
    infer_seconds = round(time.perf_counter() - proc_start, 3)

    export_start = time.perf_counter()
    _ = generate_csv_report(results)
    _ = generate_pdf_report(results[:100], title="MoodMentor Benchmark Sample Report")
    export_seconds = round(time.perf_counter() - export_start, 3)

    total_seconds = round(init_seconds + infer_seconds + export_seconds, 3)
    target_seconds = 120.0
    passed = infer_seconds < target_seconds and total_seconds < target_seconds

    emotion_dist = dict(Counter(r["emotion"] for r in results))
    uncertain_cnt = sum(1 for r in results if r["is_uncertain"])
    safety_cnt = sum(1 for r in results if r["safety_alert"]["escalation_required"])

    report: Dict[str, Any] = {
        "n_entries": n_entries,
        "batch_size": batch_size,
        "transformer_loaded": engine._classifier is not None,
        "model_name": engine.model_name if engine._classifier is not None else "heuristic-fallback",
        "init_seconds": init_seconds,
        "inference_seconds": infer_seconds,
        "export_seconds": export_seconds,
        "total_seconds": total_seconds,
        "entries_per_second": round(n_entries / infer_seconds, 2) if infer_seconds > 0 else 0.0,
        "target_seconds": target_seconds,
        "target_passed": passed,
        "emotion_distribution": emotion_dist,
        "uncertain_predictions": uncertain_cnt,
        "safety_alerts": safety_cnt,
        "environment": {
            "python_version": platform.python_version(),
            "os": f"{platform.system()} {platform.release()}",
            "machine": platform.machine(),
            "cpu_count": os.cpu_count(),
        },
    }

    if output_json:
        os.makedirs(os.path.dirname(os.path.abspath(output_json)), exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    if output_md:
        os.makedirs(os.path.dirname(os.path.abspath(output_md)), exist_ok=True)
        status_label = "PASSED" if passed else "FAILED"
        md_lines = [
            "# MoodMentor Milestone 4 Benchmark Report",
            "",
            f"- **Status**: **{status_label}** (Target: {n_entries} entries in under 2 minutes / {target_seconds:.0f}s)",
            f"- **Corpus Size**: {n_entries} entries (`batch_size={batch_size}`)",
            f"- **Model**: `{report['model_name']}` (Transformer loaded: `{report['transformer_loaded']}`)",
            f"- **Model Initialization Time**: {init_seconds} s",
            f"- **Batch Processing Time (Preprocess + VADER + DistilBERT + Recommender + Guardrails)**: **{infer_seconds} s** ({report['entries_per_second']} entries/sec)",
            f"- **Export Time (CSV + PDF)**: {export_seconds} s",
            f"- **Total End-to-End Wall Time**: **{total_seconds} s**",
            f"- **Uncertain (Low-Confidence) Predictions Flagged**: {uncertain_cnt} / {n_entries}",
            "",
            "## Test Environment Setup",
            f"- **OS**: {report['environment']['os']} ({report['environment']['machine']})",
            f"- **Python**: {report['environment']['python_version']}",
            f"- **CPU Logical Cores**: {report['environment']['cpu_count']}",
            "",
            "## Predicted Emotion Distribution",
            "| Emotion | Count |",
            "| :--- | ---: |",
        ]
        for emo, cnt in sorted(emotion_dist.items(), key=lambda x: -x[1]):
            md_lines.append(f"| {emo} | {cnt} |")

        with open(output_md, "w", encoding="utf-8") as f:
            f.write("\n".join(md_lines) + "\n")

    return report


if __name__ == "__main__":
    res = run_benchmark()
    print(json.dumps(res, indent=2))
