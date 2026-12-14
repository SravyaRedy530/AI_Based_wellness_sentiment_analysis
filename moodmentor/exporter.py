"""
Data portability & report exporters (CSV and PDF) for MoodMentor.
Generates portable CSV tables and standards-compliant multi-page PDF wellness reports
with zero heavy external C dependencies.
"""
import csv
import io
from collections import Counter
from datetime import datetime
from typing import Any, Dict, List, Optional

from moodmentor.safety import NON_CLINICAL_DISCLAIMER


def _escape_pdf_text(text: str) -> str:
    """Escapes parentheses/backslashes and strips unsupported non-Latin-1 chars for PDF Type1 fonts."""
    ascii_safe = str(text or "").encode("latin-1", "replace").decode("latin-1")
    return ascii_safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _wrap_text(text: str, width: int = 88) -> List[str]:
    """Wraps text into fixed-width lines cleanly on word boundaries."""
    words = str(text or "").replace("\r", " ").replace("\n", " ").split()
    if not words:
        return [""]
    lines: List[str] = []
    current = words[0]
    for w in words[1:]:
        if len(current) + 1 + len(w) <= width:
            current += " " + w
        else:
            lines.append(current)
            current = w
    lines.append(current)
    return lines


def generate_csv_report(records: List[Dict[str, Any]], output_path: Optional[str] = None) -> str:
    """
    Formats analysis or journal records into standard CSV with columns:
    Date, Emotion, Sentiment, Journal, Confidence, Uncertain, Recommendation
    """
    buf = io.StringIO()
    writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL)
    writer.writerow([
        "Date",
        "Emotion",
        "Sentiment",
        "Journal",
        "Confidence",
        "Uncertain",
        "Recommendation",
    ])

    for rec in records:
        d_val = rec.get("date") or rec.get("entry_date") or ""
        emo = rec.get("emotion") or rec.get("primary_emotion") or "Neutral"
        sent = rec.get("sentiment_label") or rec.get("sentiment") or "Neutral"
        if isinstance(sent, dict):
            sent = sent.get("label", "Neutral")
        text = (rec.get("text") or rec.get("content") or rec.get("journal") or "").replace("\n", " ").strip()
        conf = rec.get("confidence_percentage")
        if conf is None:
            raw_conf = float(rec.get("confidence", 0.0) or 0.0)
            conf = round(raw_conf * 100, 1) if raw_conf <= 1.0 else round(raw_conf, 1)
        conf_str = f"{conf}%"
        uncertain = "Yes" if rec.get("is_uncertain") else "No"
        suggs = rec.get("suggestions") or rec.get("recommendations") or ""
        if isinstance(suggs, list):
            suggs_str = "; ".join(str(s) for s in suggs[:2])
        else:
            suggs_str = str(suggs).replace("\n", " ")[:180]

        writer.writerow([d_val, emo, sent, text, conf_str, uncertain, suggs_str])

    csv_str = buf.getvalue()
    if output_path:
        with open(output_path, "w", encoding="utf-8", newline="") as f:
            f.write(csv_str)
    return csv_str


def generate_pdf_report(
    records: List[Dict[str, Any]],
    title: str = "MoodMentor Emotional-Tone & Wellness Report",
    user_label: str = "MoodMentor User",
    output_path: Optional[str] = None,
) -> bytes:
    """
    Builds a standards-compliant multi-page PDF 1.4 wellness summary report.

    Args:
        records: List of analyzed or journal entry dicts.
        title: Report header title.
        user_label: Owner label or corpus name.
        output_path: Optional path to write the PDF file.

    Returns:
        Raw PDF bytes starting with %PDF-1.4.
    """
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = len(records)
    emo_counts = Counter(
        str(r.get("emotion") or r.get("primary_emotion") or "Neutral").capitalize()
        for r in records
    )
    uncertain_count = sum(1 for r in records if r.get("is_uncertain"))

    # Build formatted lines with (font_size, is_bold, text)
    lines: List[tuple] = [
        (16, True, title),
        (10, False, f"Generated: {generated_at}   |   Profile/Source: {user_label}   |   Entries: {total}"),
        (9, False, "-" * 94),
        (11, True, "Responsible-Use Notice:"),
    ]
    for dline in _wrap_text(NON_CLINICAL_DISCLAIMER, 92):
        lines.append((9, False, dline))
    lines.append((9, False, ""))

    lines.append((12, True, "Emotion Distribution Summary"))
    if emo_counts:
        dist_parts = [f"{emo}: {cnt} ({round(cnt / total * 100, 1)}%)" for emo, cnt in emo_counts.most_common()]
        for dline in _wrap_text(" | ".join(dist_parts), 90):
            lines.append((10, False, dline))
    else:
        lines.append((10, False, "No emotion entries available."))
    lines.append((10, False, f"Uncertain / Low-Confidence Predictions Flagged: {uncertain_count} / {total}"))
    lines.append((9, False, "-" * 94))
    lines.append((12, True, "Entry Logs & Recommendations"))
    lines.append((9, False, ""))

    for idx, rec in enumerate(records, start=1):
        d_val = rec.get("date") or rec.get("entry_date") or "N/A"
        emo = str(rec.get("emotion") or rec.get("primary_emotion") or "Neutral").capitalize()
        sent = rec.get("sentiment_label") or rec.get("sentiment") or "Neutral"
        if isinstance(sent, dict):
            sent = sent.get("label", "Neutral")
        conf = rec.get("confidence_percentage")
        if conf is None:
            raw_conf = float(rec.get("confidence", 0.0) or 0.0)
            conf = round(raw_conf * 100, 1) if raw_conf <= 1.0 else round(raw_conf, 1)
        unc_tag = " [UNCERTAIN]" if rec.get("is_uncertain") else ""
        lines.append((10, True, f"#{idx} | {d_val} | Emotion: {emo} ({conf}%){unc_tag} | Sentiment: {sent}"))

        body = (rec.get("text") or rec.get("content") or rec.get("journal") or "").strip()
        for bline in _wrap_text(f"Text: {body[:350]}", 90):
            lines.append((9, False, bline))

        suggs = rec.get("suggestions") or rec.get("recommendations") or ""
        if isinstance(suggs, list):
            sug_str = "; ".join(str(s) for s in suggs[:2])
        else:
            sug_str = str(suggs).replace("\n", " ")[:220]
        if sug_str:
            for sline in _wrap_text(f"Support: {sug_str}", 90):
                lines.append((9, False, sline))
        lines.append((9, False, ""))

    # Paginate into Letter pages (612 x 792 pt)
    pages_lines: List[List[tuple]] = []
    cur_page: List[tuple] = []
    y = 750
    for item in lines:
        step = item[0] + 5
        if y - step < 50:
            pages_lines.append(cur_page)
            cur_page = []
            y = 750
        cur_page.append((y, item[0], item[1], item[2]))
        y -= step
    if cur_page or not pages_lines:
        pages_lines.append(cur_page)

    # Assemble PDF objects
    objects: List[bytes] = []

    # 1: Catalog, 2: Pages placeholder, 3: Helvetica, 4: Helvetica-Bold
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(b"")  # placeholder for 2 0 obj
    objects.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
    objects.append(b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n")

    page_obj_nums: List[int] = []
    next_obj = 5

    for p_num, p_items in enumerate(pages_lines, start=1):
        stream_cmds = ["BT"]
        for y_pos, fsize, is_bold, txt in p_items:
            font_ref = "/F2" if is_bold else "/F1"
            stream_cmds.append(f"{font_ref} {fsize} Tf")
            stream_cmds.append(f"1 0 0 1 46 {y_pos} Tm")
            stream_cmds.append(f"({_escape_pdf_text(txt)}) Tj")
        # Footer page number
        stream_cmds.append("/F1 8 Tf")
        stream_cmds.append("1 0 0 1 46 28 Tm")
        stream_cmds.append(f"(MoodMentor Wellness Report - Page {p_num} of {len(pages_lines)}) Tj")
        stream_cmds.append("ET")

        stream_bytes = "\n".join(stream_cmds).encode("latin-1", "replace")
        content_id = next_obj
        page_id = next_obj + 1
        next_obj += 2

        objects.append(
            f"{content_id} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )
        objects.append(
            f"{page_id} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_id} 0 R >>\nendobj\n".encode("ascii")
        )
        page_obj_nums.append(page_id)

    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_nums)
    objects[1] = f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {len(page_obj_nums)} >>\nendobj\n".encode("ascii")

    # Build final PDF with exact xref offsets
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: List[int] = [0]
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    out.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    pdf_bytes = bytes(out)

    if output_path:
        with open(output_path, "wb") as f:
            f.write(pdf_bytes)
    return pdf_bytes
