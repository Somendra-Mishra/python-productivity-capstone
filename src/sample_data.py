"""Deterministic sample data for demonstrations, charts and tests."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from .models import Task, auto_priority, validate_task
from .storage import CSVStorage

TITLES: dict[str, list[str]] = {
    "Work": [
        "Prepare capstone proposal",
        "Submit weekly project update",
        "Review database assignment",
        "Prepare presentation slides",
        "Attend team stand-up",
        "Update project tracker",
        "Write client email",
        "Organize project files",
    ],
    "Study": [
        "Revise pandas notes",
        "Practice Python exercises",
        "Read data visualization chapter",
        "Solve statistics worksheet",
        "Watch ML lecture",
        "Build practice chart",
        "Review SQL joins",
        "Complete mock test",
    ],
    "Health": [
        "Morning walk",
        "30-minute workout",
        "Meal prep for week",
        "Drink 2L water",
        "Sleep before 11 PM",
        "Evening stretch",
        "Doctor appointment",
        "Weekly health check",
    ],
    "Personal": [
        "Update CV",
        "Call family",
        "Clean study desk",
        "Plan weekend trip",
        "Read 20 pages",
        "Buy groceries",
        "Backup laptop",
        "Journal for 10 minutes",
    ],
    "Finance": [
        "Pay internet bill",
        "Track monthly expenses",
        "Review savings goal",
        "Renew bus pass",
        "Compare insurance plans",
        "Set budget for month",
        "Check bank statement",
        "Pay electricity bill",
    ],
}

ESTIMATES = (30, 45, 60, 90, 120, 15, 75, 100)
DUE_OFFSETS = (2, 4, 6, 8, 10)
COMPLETION_DELAYS = (0, 1, 2, 3)
PENDING_INDEXES = {4, 9, 14, 19, 24}
IN_PROGRESS_INDEXES = {7, 17, 27}


def build_sample_tasks(reference_date: date | None = None) -> list[Task]:
    """Build 40 deterministic tasks spread over the previous eight weeks."""
    today = reference_date or date.today()
    tasks: list[Task] = []
    index = 0

    for category, titles in TITLES.items():
        for title in titles:
            created = today - timedelta(days=56 - int(index * 56 / 39))
            due = created + timedelta(days=DUE_OFFSETS[index % len(DUE_OFFSETS)])
            estimated = ESTIMATES[index % len(ESTIMATES)]

            if index in PENDING_INDEXES:
                status = "Pending"
                completed_date = ""
                actual = None
            elif index in IN_PROGRESS_INDEXES:
                status = "In Progress"
                completed_date = ""
                actual = None
            else:
                status = "Completed"
                completed = min(created + timedelta(days=COMPLETION_DELAYS[index % len(COMPLETION_DELAYS)]), today)
                completed_date = completed.isoformat()
                actual = max(5, estimated + (-15, 0, 10, 20)[index % 4])

            if index % 7 == 0:
                priority_mode = "manual"
                priority = ("High", "Medium", "Low")[index % 3]
            else:
                priority_mode = "auto"
                priority = auto_priority(due.isoformat(), created)

            tags = category.lower()
            if category in {"Work", "Study"}:
                tags = f"{tags};capstone"

            task = Task(
                task_id=f"T{index + 1:04d}",
                title=title,
                description=f"Sample record for {category.lower()} productivity tracking.",
                category=category,
                priority=priority,
                priority_mode=priority_mode,
                status=status,
                created_date=created.isoformat(),
                due_date=due.isoformat(),
                completed_date=completed_date,
                estimated_minutes=estimated,
                actual_minutes=actual,
                tags=tags,
            )
            tasks.append(validate_task(task, today=today))
            index += 1

    return tasks


def write_sample_file(path: Path, reference_date: date | None = None) -> Path:
    """Write the deterministic sample dataset to a CSV file."""
    tasks = build_sample_tasks(reference_date)
    CSVStorage(path).save(tasks)
    return path


def seed_active_data(active_path: Path, reference_date: date | None = None) -> Path:
    """Replace the active dataset with a fresh deterministic sample."""
    return write_sample_file(active_path, reference_date)
