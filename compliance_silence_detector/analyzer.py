"""Core silence detection analyzer for Compliance Silence Detector."""
from datetime import datetime
from typing import List

from .models import (
    AnalysisResult,
    SubmissionLog,
    SilenceRecord,
    classify_severity,
    get_suggested_action,
)


def calculate_silence_days(submission: SubmissionLog, reference_date: datetime) -> int:
    """Calculate silence days from submission timestamp to reference date.

    Args:
        submission: The submission log entry
        reference_date: The reference date to calculate silence from

    Returns:
        Number of days the submission has been in silence
    """
    if submission.feedback_timestamp is not None:
        # Has feedback — not silent
        return 0
    delta = reference_date - submission.timestamp
    return max(0, delta.days)


def detect_silence(submissions: List[SubmissionLog], threshold_days: int) -> List[SilenceRecord]:
    """Detect silence records from submissions based on threshold.

    Args:
        submissions: List of submission logs
        threshold_days: Number of days to consider as silence threshold

    Returns:
        List of SilenceRecord objects for submissions exceeding threshold
    """
    reference_date = datetime.now()
    silence_records: List[SilenceRecord] = []

    for submission in submissions:
        silence_days = calculate_silence_days(submission, reference_date)

        # Only record if silence_days >= threshold and has no feedback
        if submission.feedback_timestamp is None and silence_days >= threshold_days:
            severity = classify_severity(silence_days)
            suggested = get_suggested_action(severity, submission.category)
            record = SilenceRecord(
                submission=submission,
                silence_days=silence_days,
                severity=severity,
                suggested_action=suggested,
            )
            silence_records.append(record)

    # Sort by silence_days descending (most severe first)
    silence_records.sort(key=lambda r: r.silence_days, reverse=True)
    return silence_records


def analyze_category_breakdown(
    submissions: List[SubmissionLog], silence_records: List[SilenceRecord]
) -> dict[str, dict[str, int]]:
    """Analyze category-wise breakdown of submissions and silence records.

    Args:
        submissions: All submission logs
        silence_records: Detected silence records

    Returns:
        Dictionary mapping category to {"total": int, "silent": int}
    """
    breakdown: dict[str, dict[str, int]] = {}

    # Initialize categories from submissions
    for submission in submissions:
        cat = submission.category
        if cat not in breakdown:
            breakdown[cat] = {"total": 0, "silent": 0}
        breakdown[cat]["total"] += 1

    # Mark silent ones
    silent_ids = {r.submission.id for r in silence_records}
    for submission in submissions:
        if submission.id in silent_ids:
            breakdown[submission.category]["silent"] += 1

    return breakdown


def analyze(input_logs: List[SubmissionLog], threshold_days: int) -> AnalysisResult:
    """Main analysis function for silence detection.

    Args:
        input_logs: List of loaded submission logs
        threshold_days: Silence threshold in days

    Returns:
        AnalysisResult containing all analysis data
    """
    total_submissions = len(input_logs)

    # Detect silence records
    silence_records = detect_silence(input_logs, threshold_days)
    silent_count = len(silence_records)

    # Calculate silence rate
    silence_rate = silent_count / total_submissions if total_submissions > 0 else 0.0

    # Category breakdown
    category_breakdown = analyze_category_breakdown(input_logs, silence_records)

    return AnalysisResult(
        total_submissions=total_submissions,
        silent_count=silent_count,
        silence_rate=silence_rate,
        silence_records=silence_records,
        category_breakdown=category_breakdown,
    )
