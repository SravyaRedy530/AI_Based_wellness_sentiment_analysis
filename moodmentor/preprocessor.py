"""
Text preprocessing and corpus loading utilities for MoodMentor.
Supports single strings, .txt files, and .csv files while preserving
affective punctuation, negations, and sentiment cues.
"""
import csv
import os
import re
from typing import Any, Dict, List, Optional


URL_PATTERN = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
WHITESPACE_PATTERN = re.compile(r"\s+")
CONTROL_CHARS_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def preprocess_text(text: Any, max_length: int = 1000) -> str:
    """
    Normalizes input text for emotion and sentiment inference.

    Args:
        text: Raw user or corpus text.
        max_length: Maximum character length retained after cleaning.

    Returns:
        Cleaned string ready for VADER/DistilBERT scoring.

    Raises:
        ValueError: If text is None or empty after normalization.
    """
    if text is None or not isinstance(text, str):
        raise ValueError("Input text must be a non-empty string.")

    cleaned = CONTROL_CHARS_PATTERN.sub(" ", text)
    cleaned = URL_PATTERN.sub("[URL]", cleaned)
    cleaned = WHITESPACE_PATTERN.sub(" ", cleaned).strip()

    if not cleaned:
        raise ValueError("Input text cannot be empty or whitespace only.")

    return cleaned[:max_length]


def load_corpus(
    file_path: str,
    text_column: Optional[str] = None,
    date_column: Optional[str] = None,
) -> List[Dict[str, str]]:
    """
    Loads reflective entries from a .txt (one entry per non-empty line)
    or .csv file into normalized records.

    Args:
        file_path: Path to a .txt or .csv corpus file.
        text_column: Optional CSV column name containing text. Auto-detected if omitted.
        date_column: Optional CSV column name containing dates.

    Returns:
        List of dicts with keys 'index', 'date', and 'text'.
    """
    if not file_path or not os.path.exists(file_path):
        raise FileNotFoundError(f"Corpus file not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    records: List[Dict[str, str]] = []

    if ext == ".txt":
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            for idx, line in enumerate(f, start=1):
                raw = line.strip()
                if raw:
                    records.append({
                        "index": str(idx),
                        "date": "",
                        "text": preprocess_text(raw),
                    })
    elif ext == ".csv":
        with open(file_path, "r", encoding="utf-8-sig", newline="", errors="replace") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                raise ValueError(f"CSV file '{file_path}' contains no header row.")

            candidate_cols = [
                text_column,
                "text",
                "journal",
                "Journal",
                "content",
                "Content",
                "entry",
                "message",
                "reflection",
            ]
            resolved_col = next(
                (c for c in candidate_cols if c and c in reader.fieldnames),
                reader.fieldnames[0],
            )
            resolved_date = next(
                (c for c in [date_column, "date", "Date", "entry_date", "timestamp"] if c and c in reader.fieldnames),
                None,
            )

            for idx, row in enumerate(reader, start=1):
                raw_val = (row.get(resolved_col) or "").strip()
                if raw_val:
                    records.append({
                        "index": str(idx),
                        "date": (row.get(resolved_date) or "").strip() if resolved_date else "",
                        "text": preprocess_text(raw_val),
                    })
    else:
        raise ValueError(f"Unsupported corpus format '{ext}'. Please provide a .txt or .csv file.")

    if not records:
        raise ValueError(f"No valid non-empty text entries found in '{file_path}'.")

    return records
