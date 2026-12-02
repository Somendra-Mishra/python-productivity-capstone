"""Task model, date helpers, and validation rules."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from .config import CATEGORIES, PRIORITIES, PRIORITY_MODES, STATUSES
from .exceptions import ValidationError

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_TAG_RE = re.compile(r"^[A-Za-z0-9 _-]+$")


def today_iso() -> str:
    """Return today's date in ISO format."""
    return date.today().isoformat()


def parse_iso_date(value: str, field_name: str = "Date") -> date:
    """Parse and validate a strict YYYY-MM-DD date."""
    cleaned = (value or "").strip()
    if not _DATE_RE.fullmatch(cleaned):
        raise ValidationError(f"{field_name} must use the YYYY-MM-DD format.")
    try:
        return date.fromisoformat(cleaned)
    except ValueError as exc:
        raise ValidationError(f"{field_name} is not a valid calendar date: {cleaned}") from exc


def auto_priority(due_date: str, reference_date: date | None = None) -> str:
    """Assign priority from the number of days until the due date."""
    due = parse_iso_date(due_date, "Due date")
    base = reference_date or date.today()
    days_left = (due - base).days
    if days_left <= 2:
        return "High"
    if days_left <= 7:
        return "Medium"
    return "Low"


def normalize_tags(raw: str) -> str:
    """Convert tags into a clean semicolon-separated string."""
    text = (raw or "").replace(",", ";")
    parts = [part.strip() for part in text.split(";") if part.strip()]
    if len(parts) > 5:
        raise ValidationError("A task can have at most 5 tags.")

    cleaned: list[str] = []
    seen: set[str] = set()
    for part in parts:
        if len(part) > 20:
            raise ValidationError("Each tag must be 20 characters or fewer.")
        if not _TAG_RE.fullmatch(part):
            raise ValidationError(
                "Tags may contain only letters, numbers, spaces, hyphens and underscores."
            )
        key = part.lower()
        if key not in seen:
            seen.add(key)
            cleaned.append(part)
    return ";".join(cleaned)


@dataclass
class Task:
    """A single productivity task."""

    task_id: str
    title: str
    description: str = ""
    category: str = "Other"
    priority: str = "Medium"
    priority_mode: str = "auto"
    status: str = "Pending"
    created_date: str = field(default_factory=today_iso)
    due_date: str = ""
    completed_date: str = ""
    estimated_minutes: int = 30
    actual_minutes: int | None = None
    tags: str = ""

    def to_dict(self) -> dict[str, str]:
        """Return a CSV-safe dictionary."""
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "priority": self.priority,
            "priority_mode": self.priority_mode,
            "status": self.status,
            "created_date": self.created_date,
            "due_date": self.due_date,
            "completed_date": self.completed_date,
            "estimated_minutes": str(self.estimated_minutes),
            "actual_minutes": "" if self.actual_minutes is None else str(self.actual_minutes),
            "tags": self.tags,
        }

    @classmethod
    def from_dict(cls, row: dict[str, Any]) -> "Task":
        """Build a task from a CSV row."""
        def clean(key: str) -> str:
            value = row.get(key, "")
            return "" if value is None else str(value).strip()

        estimated_raw = clean("estimated_minutes")
        if not estimated_raw:
            raise ValidationError("Estimated minutes are required.")
        try:
            estimated = int(estimated_raw)
        except ValueError as exc:
            raise ValidationError("Estimated minutes must be a whole number.") from exc

        actual_raw = clean("actual_minutes")
        actual: int | None
        if actual_raw == "":
            actual = None
        else:
            try:
                actual = int(actual_raw)
            except ValueError as exc:
                raise ValidationError("Actual minutes must be a whole number.") from exc

        return cls(
            task_id=clean("task_id"),
            title=clean("title"),
            description=clean("description"),
            category=clean("category") or "Other",
            priority=clean("priority") or "Medium",
            priority_mode=clean("priority_mode") or "auto",
            status=clean("status") or "Pending",
            created_date=clean("created_date"),
            due_date=clean("due_date"),
            completed_date=clean("completed_date"),
            estimated_minutes=estimated,
            actual_minutes=actual,
            tags=clean("tags"),
        )


def validate_task(task: Task, today: date | None = None) -> Task:
    """Validate and normalise a task. Raises ValidationError on failure."""
    reference_day = today or date.today()

    task.task_id = (task.task_id or "").strip()
    if not task.task_id or not re.fullmatch(r"T\d{4,}", task.task_id):
        raise ValidationError("Task ID must look like T0001.")

    task.title = (task.title or "").strip()
    if not task.title:
        raise ValidationError("Title cannot be empty.")
    if len(task.title) > 100:
        raise ValidationError("Title must be 100 characters or fewer.")

    task.description = (task.description or "").strip()
    if len(task.description) > 300:
        raise ValidationError("Description must be 300 characters or fewer.")

    if task.category not in CATEGORIES:
        raise ValidationError(
            f"Category must be one of: {', '.join(CATEGORIES)}."
        )

    if task.priority_mode not in PRIORITY_MODES:
        raise ValidationError("Priority mode must be 'auto' or 'manual'.")

    if not task.priority and task.priority_mode == "auto":
        task.priority = auto_priority(task.due_date, reference_day)
    if task.priority not in PRIORITIES:
        raise ValidationError(f"Priority must be one of: {', '.join(PRIORITIES)}.")

    if task.status not in STATUSES:
        raise ValidationError(f"Status must be one of: {', '.join(STATUSES)}.")

    created = parse_iso_date(task.created_date, "Created date")
    if created > reference_day:
        raise ValidationError("Created date cannot be in the future.")
    due = parse_iso_date(task.due_date, "Due date")
    if due < created:
        # Past due dates are allowed for logging overdue work, but a due date
        # before the task was created is usually a data-entry mistake.
        raise ValidationError("Due date cannot be earlier than the created date.")

    if not isinstance(task.estimated_minutes, int) or isinstance(task.estimated_minutes, bool):
        raise ValidationError("Estimated minutes must be a whole number.")
    if not 1 <= task.estimated_minutes <= 1440:
        raise ValidationError("Estimated minutes must be between 1 and 1440.")

    task.tags = normalize_tags(task.tags)

    if task.status == "Completed":
        if not task.completed_date:
            raise ValidationError("Completed tasks require a completed date.")
        completed = parse_iso_date(task.completed_date, "Completed date")
        if completed < created:
            raise ValidationError("Completed date cannot be earlier than the created date.")
        if completed > reference_day:
            raise ValidationError("Completed date cannot be in the future.")
        if task.actual_minutes is None:
            task.actual_minutes = task.estimated_minutes
        if not isinstance(task.actual_minutes, int) or isinstance(task.actual_minutes, bool):
            raise ValidationError("Actual minutes must be a whole number.")
        if not 0 <= task.actual_minutes <= 1440:
            raise ValidationError("Actual minutes must be between 0 and 1440.")
    else:
        if task.completed_date:
            raise ValidationError("Only completed tasks can have a completed date.")
        if task.actual_minutes is not None:
            if not isinstance(task.actual_minutes, int) or isinstance(task.actual_minutes, bool):
                raise ValidationError("Actual minutes must be a whole number.")
            if not 0 <= task.actual_minutes <= 1440:
                raise ValidationError("Actual minutes must be between 0 and 1440.")

    return task
