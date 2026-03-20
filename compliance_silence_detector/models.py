"""Data models for Compliance Silence Detector."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class Severity(Enum):
    """Severity level for silence detection."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SubmissionLog:
    """Represents a single submission log entry."""
    id: str
    timestamp: datetime
    content: str
    category: str
    feedback_timestamp: Optional[datetime] = None
    feedback_content: Optional[str] = None

    def __post_init__(self) -> None:
        """Validate fields after initialization."""
        if not self.id:
            raise ValueError("id cannot be empty")
        if not self.content:
            raise ValueError("content cannot be empty")
        if self.feedback_timestamp is not None and self.timestamp > self.feedback_timestamp:
            raise ValueError("feedback_timestamp cannot be earlier than timestamp")

    @property
    def is_silent(self) -> bool:
        """Check if this submission has no feedback."""
        return self.feedback_timestamp is None

    @property
    def silence_days(self) -> Optional[int]:
        """Calculate silence days from timestamp to now, or to feedback if available."""
        if self.feedback_timestamp is not None:
            return None
        reference = datetime.now()
        delta = reference - self.timestamp
        return delta.days


@dataclass
class SilenceRecord:
    """Represents a detected silence record."""
    submission: SubmissionLog
    silence_days: int
    severity: Severity
    suggested_action: str

    def __post_init__(self) -> None:
        """Validate fields after initialization."""
        if self.silence_days < 0:
            raise ValueError("silence_days cannot be negative")
        if not isinstance(self.severity, Severity):
            raise ValueError("severity must be a Severity enum value")
        if not self.suggested_action:
            raise ValueError("suggested_action cannot be empty")


@dataclass
class AnalysisResult:
    """Represents the result of silence analysis."""
    total_submissions: int
    silent_count: int
    silence_rate: float
    silence_records: list[SilenceRecord]
    category_breakdown: dict[str, dict[str, int]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate fields after initialization."""
        if self.total_submissions < 0:
            raise ValueError("total_submissions cannot be negative")
        if self.silent_count < 0:
            raise ValueError("silent_count cannot be negative")
        if self.silent_count > self.total_submissions:
            raise ValueError("silent_count cannot exceed total_submissions")
        if not (0.0 <= self.silence_rate <= 1.0):
            raise ValueError("silence_rate must be between 0.0 and 1.0")


def classify_severity(silence_days: int) -> Severity:
    """Classify severity based on silence days."""
    if silence_days < 7:
        return Severity.LOW
    elif silence_days < 14:
        return Severity.MEDIUM
    elif silence_days <= 30:
        return Severity.HIGH
    else:
        return Severity.CRITICAL


def get_suggested_action(severity: Severity, category: str) -> str:
    """Get suggested action based on severity and category."""
    actions = {
        Severity.LOW: f"持續觀察 [{category}] 類別提交狀態",
        Severity.MEDIUM: f"主動聯繫監管部門確認 [{category}] 類別進度",
        Severity.HIGH: f"立即跟進 [{category}] 類別，超過30天需升級處理",
        Severity.CRITICAL: f"緊急處理 [{category}] 類別，建議直接聯繫監管部門負責人",
    }
    return actions[severity]
