"""Data loader for Compliance Silence Detector.

Supports CSV and JSON format submission logs with auto-detection
and fault tolerance for missing fields.
"""
import csv
import json
import os
from datetime import datetime
from typing import List, Union

from .models import SubmissionLog


def load_submission_logs(file_path: str) -> List[SubmissionLog]:
    """Load submission logs from a CSV or JSON file.

    Automatically detects file format based on extension.

    Args:
        file_path: Path to the submission log file (CSV or JSON)

    Returns:
        List of SubmissionLog objects

    Raises:
        FileNotFoundError: If the file does not exist
        ValueError: If the file format is unsupported or data is invalid
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".csv":
        return _load_csv(file_path)
    elif ext == ".json":
        return _load_json(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}. Use .csv or .json")


def _load_csv(path: str) -> List[SubmissionLog]:
    """Load submission logs from a CSV file.

    Expected CSV columns: id, timestamp, content, category,
                          feedback_timestamp, feedback_content

    Args:
        path: Path to the CSV file

    Returns:
        List of SubmissionLog objects

    Raises:
        ValueError: If required columns are missing or data is invalid
    """
    logs: List[SubmissionLog] = []

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        # Check for required columns
        if reader.fieldnames is None:
            raise ValueError("CSV file is empty or has no headers")

        # Validate required columns exist
        required = {"id", "timestamp", "content"}
        missing = required - set(reader.fieldnames)
        if missing:
            raise ValueError(f"CSV missing required columns: {', '.join(missing)}")

        for row_num, row in enumerate(reader, start=2):
            try:
                # Parse timestamp (required)
                timestamp = _parse_datetime(row.get("timestamp", ""))
                if timestamp is None:
                    # Fallback: try to infer from other rows or skip
                    timestamp = datetime.now()

                # Parse feedback_timestamp (optional)
                feedback_ts = _parse_datetime(row.get("feedback_timestamp", ""))

                # Parse content (required)
                content = row.get("content", "").strip()
                if not content:
                    content = f"[No content provided in row {row_num}]"

                # Parse category (optional, default 'unknown')
                category = row.get("category", "").strip()
                if not category:
                    category = "unknown"

                # Parse feedback_content (optional)
                feedback_content = row.get("feedback_content", "").strip() or None

                log = SubmissionLog(
                    id=row.get("id", f"row_{row_num}").strip(),
                    timestamp=timestamp,
                    content=content,
                    category=category,
                    feedback_timestamp=feedback_ts,
                    feedback_content=feedback_content,
                )
                logs.append(log)

            except Exception as e:
                # Fault tolerance: skip invalid rows with a warning
                print(f"Warning: Skipping row {row_num} due to error: {e}")
                continue

    return logs


def _load_json(path: str) -> List[SubmissionLog]:
    """Load submission logs from a JSON file.

    Expected JSON structure:
    {
        "submissions": [
            {
                "id": "...",
                "timestamp": "YYYY-MM-DDTHH:MM:SS",
                "content": "...",
                "category": "...",
                "feedback_timestamp": "YYYY-MM-DDTHH:MM:SS" | null,
                "feedback_content": "..." | null
            }
        ]
    }

    Or a plain array of objects.

    Args:
        path: Path to the JSON file

    Returns:
        List of SubmissionLog objects

    Raises:
        ValueError: If JSON structure is invalid or data is invalid
    """
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    # Handle both {"submissions": [...]} and plain [...]
    if isinstance(data, dict):
        if "submissions" in data:
            items = data["submissions"]
        else:
            items = [data]
    elif isinstance(data, list):
        items = data
    else:
        raise ValueError("JSON must be an object with 'submissions' key or a plain array")

    logs: List[SubmissionLog] = []

    for idx, item in enumerate(items):
        try:
            # Parse timestamp (required)
            timestamp = _parse_datetime(item.get("timestamp", ""))
            if timestamp is None:
                timestamp = datetime.now()

            # Parse feedback_timestamp (optional)
            feedback_ts = _parse_datetime(item.get("feedback_timestamp"))

            # Parse content (required)
            content = item.get("content", "").strip()
            if not content:
                content = f"[No content provided in item {idx}]"

            # Parse category (optional, default 'unknown')
            category = item.get("category", "").strip()
            if not category:
                category = "unknown"

            # Parse feedback_content (optional)
            feedback_content = item.get("feedback_content")
            if feedback_content and isinstance(feedback_content, str):
                feedback_content = feedback_content.strip() or None
            else:
                feedback_content = None

            log = SubmissionLog(
                id=item.get("id", f"item_{idx}").strip(),
                timestamp=timestamp,
                content=content,
                category=category,
                feedback_timestamp=feedback_ts,
                feedback_content=feedback_content,
            )
            logs.append(log)

        except Exception as e:
            # Fault tolerance: skip invalid items with a warning
            print(f"Warning: Skipping item {idx} due to error: {e}")
            continue

    return logs


def _parse_datetime(value: Union[str, None]) -> Union[datetime, None]:
    """Parse a datetime string in various formats.

    Supported formats:
    - ISO format: YYYY-MM-DDTHH:MM:SS, YYYY-MM-DD HH:MM:SS
    - Common format: YYYY-MM-DD HH:MM:SS
    - Date only: YYYY-MM-DD

    Args:
        value: datetime string or None

    Returns:
        datetime object or None if parsing fails
    """
    if value is None or (isinstance(value, str) and not value.strip()):
        return None

    if isinstance(value, datetime):
        return value

    value = value.strip()

    # Try ISO format first
    formats = [
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue

    # Last resort: try fromisoformat
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None
