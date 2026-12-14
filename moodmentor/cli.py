"""
Command-Line Interface (CLI) for MoodMentor.
Install via `pip install -e .` or `pip install .`, then run `moodmentor --help`.
"""
import json
import sys
import click

from moodmentor.analyzer import MoodMentorEngine
from moodmentor.benchmark import run_benchmark
from moodmentor.exporter import generate_csv_report, generate_pdf_report
from moodmentor.safety import NON_CLINICAL_DISCLAIMER

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


@click.group()
@click.version_option(version="1.0.0", prog_name="moodmentor")
def main() -> None:
    """MoodMentor CLI: Emotional-tone analytics, coping suggestions, batch corpus processing, and reporting."""


@main.command()
@click.argument("text", required=False)
@click.option("--threshold", default=0.50, show_default=True, type=float, help="Recommendation confidence threshold.")
@click.option("--json-output", "as_json", is_flag=True, help="Output structured JSON.")
@click.option("--fast", is_flag=True, help="Use lightweight heuristic scoring without loading DistilBERT weights.")
def analyze(text: str, threshold: float, as_json: bool, fast: bool) -> None:
    """Analyze a single reflection text string and display emotion, sentiment, uncertainty, and recommendations."""
    if not text or not str(text).strip():
        click.echo("Error [HTTP 400 / Invalid Input]: Reflection text cannot be empty.", err=True)
        click.echo("Recovery: Provide non-empty text, e.g.: moodmentor analyze \"I feel proud of our progress\"", err=True)
        sys.exit(2)

    engine = MoodMentorEngine(use_transformer=not fast)
    try:
        res = engine.analyze_text(text, threshold=threshold)
    except ValueError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(2)

    if as_json:
        click.echo(json.dumps(res, indent=2))
        return

    click.echo("=" * 68)
    click.echo("MoodMentor Analysis Result")
    click.echo("=" * 68)
    click.echo(f"Input Text  : {res['text']}")
    click.echo(f"Emotion     : {res['emotion']} ({res['confidence_percentage']}% | {res['uncertainty']['confidence_level']})")
    click.echo(f"Sentiment   : {res['sentiment_label']} (VADER compound: {res['sentiment_score']:+.4f})")

    if res["is_uncertain"]:
        click.echo(f"[!] UNCERTAIN INFERENCE: {res['uncertainty']['uncertainty_note']}")

    if res["safety_alert"]["escalation_required"]:
        click.echo("\n[URGENT SUPPORT NOTICE]")
        click.echo(res["safety_alert"]["message"])
        for item in res["safety_alert"]["resources"]:
            click.echo(f"  - {item['name']}: {item['contact']}")

    click.echo("\nRecommended Wellness Supports:")
    for idx, rec in enumerate(res["recommendations"], start=1):
        click.echo(f"  {idx}. {rec}")
    click.echo("-" * 68)
    click.echo(f"Notice: {NON_CLINICAL_DISCLAIMER}")


@main.command()
@click.argument("input_file", type=click.Path())
@click.option("--csv-out", "-o", default=None, help="Save batch analysis results to CSV file.")
@click.option("--pdf-out", default=None, help="Save formatted summary wellness report to PDF file.")
@click.option("--threshold", default=0.50, show_default=True, type=float, help="Recommendation confidence threshold.")
@click.option("--batch-size", default=32, show_default=True, type=int, help="Inference batch size.")
@click.option("--fast", is_flag=True, help="Use lightweight heuristic scoring without loading DistilBERT weights.")
def batch(input_file: str, csv_out: str, pdf_out: str, threshold: float, batch_size: int, fast: bool) -> None:
    """Analyze a .txt or .csv corpus file end-to-end and optionally export CSV and PDF reports."""
    engine = MoodMentorEngine(use_transformer=not fast)
    try:
        summary = engine.analyze_corpus_file(input_file, threshold=threshold, batch_size=batch_size)
    except (FileNotFoundError, ValueError) as exc:
        click.echo(f"Error processing corpus '{input_file}': {exc}", err=True)
        click.echo("Recovery: Verify the file exists, is .txt or .csv, and contains non-empty entries.", err=True)
        sys.exit(2)

    results = summary["results"]
    click.echo(
        f"Processed {summary['total_entries']} entries from '{input_file}' in "
        f"{summary['elapsed_seconds']}s ({summary['entries_per_second']} entries/sec)."
    )

    if csv_out:
        generate_csv_report(results, output_path=csv_out)
        click.echo(f"CSV report saved to: {csv_out}")

    if pdf_out:
        generate_pdf_report(results, user_label=input_file, output_path=pdf_out)
        click.echo(f"PDF report saved to: {pdf_out}")

    if not csv_out and not pdf_out:
        for r in results[:5]:
            click.echo(f"  [{r['index']}] {r['emotion']} ({r['confidence_percentage']}%) | {r['sentiment_label']} -> {r['text'][:70]}")
        if len(results) > 5:
            click.echo(f"  ... ({len(results) - 5} more rows; pass --csv-out or --pdf-out to export all)")


@main.command()
@click.option("--n", "n_entries", default=500, show_default=True, type=int, help="Number of entries to benchmark.")
@click.option("--batch-size", default=32, show_default=True, type=int, help="Inference batch size.")
@click.option("--json-out", default=None, help="Optional path to save JSON benchmark metrics.")
@click.option("--md-out", default=None, help="Optional path to save Markdown benchmark report.")
@click.option("--fast", is_flag=True, help="Benchmark preprocessing + VADER + heuristic pipeline without HF weights.")
def benchmark(n_entries: int, batch_size: int, json_out: str, md_out: str, fast: bool) -> None:
    """Run throughput benchmark verifying 500 entries complete in under 2 minutes."""
    click.echo(f"Running MoodMentor benchmark on {n_entries} entries (batch_size={batch_size})...")
    report = run_benchmark(
        n_entries=n_entries,
        batch_size=batch_size,
        use_transformer=not fast,
        output_json=json_out,
        output_md=md_out,
    )
    status = "PASSED" if report["target_passed"] else "FAILED"
    click.echo(f"Status          : {status} (Target < {report['target_seconds']}s)")
    click.echo(f"Model           : {report['model_name']}")
    click.echo(f"Init Time       : {report['init_seconds']}s")
    click.echo(f"Inference Time  : {report['inference_seconds']}s ({report['entries_per_second']} entries/sec)")
    click.echo(f"Export Time     : {report['export_seconds']}s")
    click.echo(f"Total Wall Time : {report['total_seconds']}s")
    if json_out:
        click.echo(f"Saved JSON report to {json_out}")
    if md_out:
        click.echo(f"Saved Markdown report to {md_out}")


@main.command()
@click.option("--web", is_flag=True, help="Launch the standalone Streamlit Admin Dashboard on port 8502.")
@click.option("--port", default=8502, show_default=True, type=int, help="Port for --web Admin Dashboard.")
def admin(web: bool, port: int) -> None:
    """View the live Admin Dashboard telemetry in CMD (or launch web portal with --web)."""
    if web:
        import os
        import subprocess

        admin_script = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "frontend", "admin_app.py")
        )
        click.echo(f"Launching Separate Admin Dashboard at http://localhost:{port} ...")
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", admin_script, f"--server.port={port}"],
            check=False,
        )
        return

    from moodmentor.admin_cli import render_cmd_admin_dashboard
    render_cmd_admin_dashboard()


@main.command()
def info() -> None:
    """Print package metadata, supported formats, and responsible-use guardrails."""
    click.echo("MoodMentor v1.0.0 - AI Emotional-Tone Analytics & Wellness Package")
    click.echo("Supported Corpus Formats : .txt (line-delimited), .csv")
    click.echo("Supported Exports        : CSV, PDF 1.4")
    click.echo(f"Disclaimer               : {NON_CLINICAL_DISCLAIMER}")


if __name__ == "__main__":
    main()
