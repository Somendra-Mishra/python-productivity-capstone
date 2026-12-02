"""Task CRUD, search, filtering and persistence orchestration."""

from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path

from .config import PRIORITY_ORDER, STATUS_ORDER
from .exceptions import TaskNotFoundError
from .models import (
    Task,
    auto_priority,
    today_iso,
    validate_task,
)
from .storage import CSVStorage


class TaskManager:
    """Manage an in-memory task collection backed by CSV storage."""

    def __init__(self, storage: CSVStorage):
        self.storage = storage
        self.tasks: list[Task] = []
        self.load_errors: list[str] = []
        self.reload()

    def reload(self) -> None:
        self.tasks, self.load_errors = self.storage.load()

    def save(self) -> None:
        self.storage.save(self.tasks)

    def _next_id(self) -> str:
        numbers: list[int] = []
        for task in self.tasks:
            match = re.fullmatch(r"T(\d{4,})", task.task_id)
            if match:
                numbers.append(int(match.group(1)))
        return f"T{(max(numbers, default=0) + 1):04d}"

    def get_task(self, task_id: str) -> Task:
        cleaned = (task_id or "").strip().upper()
        for task in self.tasks:
            if task.task_id.upper() == cleaned:
                return task
        raise TaskNotFoundError(f"Task {cleaned or task_id!r} was not found.")

    def add_task(
        self,
        *,
        title: str,
        due_date: str,
        description: str = "",
        category: str = "Other",
        priority: str = "",
        estimated_minutes: int = 30,
        tags: str = "",
        status: str = "Pending",
        completed_date: str = "",
        actual_minutes: int | None = None,
        created_date: str | None = None,
    ) -> Task:
        """Create, validate and persist a new task."""
        created = (created_date or today_iso()).strip()
        priority_mode = "manual" if priority else "auto"
        priority_value = priority or auto_priority(due_date)
        task = Task(
            task_id=self._next_id(),
            title=title,
            description=description,
            category=category,
            priority=priority_value,
            priority_mode=priority_mode,
            status=status,
            created_date=created,
            due_date=due_date,
            completed_date=completed_date,
            estimated_minutes=estimated_minutes,
            actual_minutes=actual_minutes,
            tags=tags,
        )
        validate_task(task)

        previous = list(self.tasks)
        self.tasks.append(task)
        try:
            self.save()
        except Exception:
            self.tasks = previous
            raise
        return task

    def update_task(self, task_id: str, **changes: object) -> Task:
        """Update selected fields of a task and persist the change."""
        original = self.get_task(task_id)
        updated = replace(original)

        if "title" in changes:
            updated.title = str(changes["title"])
        if "description" in changes:
            updated.description = str(changes["description"])
        if "category" in changes:
            updated.category = str(changes["category"])
        if "due_date" in changes:
            updated.due_date = str(changes["due_date"])
        if "estimated_minutes" in changes:
            updated.estimated_minutes = int(changes["estimated_minutes"])  # type: ignore[arg-type]
        if "tags" in changes:
            updated.tags = str(changes["tags"])

        if "priority" in changes:
            priority_value = str(changes["priority"] or "").strip()
            if priority_value.lower() in {"", "auto"}:
                updated.priority_mode = "auto"
                updated.priority = auto_priority(updated.due_date)
            else:
                updated.priority_mode = "manual"
                updated.priority = priority_value
        elif updated.priority_mode == "auto" and "due_date" in changes:
            updated.priority = auto_priority(updated.due_date)

        new_status = str(changes.get("status", updated.status))
        if "status" in changes:
            updated.status = new_status

        if updated.status == "Completed":
            if "completed_date" in changes:
                updated.completed_date = str(changes["completed_date"])
            elif not updated.completed_date:
                updated.completed_date = today_iso()

            if "actual_minutes" in changes and changes["actual_minutes"] is not None:
                updated.actual_minutes = int(changes["actual_minutes"])  # type: ignore[arg-type]
            elif updated.actual_minutes is None:
                updated.actual_minutes = updated.estimated_minutes
        else:
            updated.completed_date = ""
            if "actual_minutes" in changes and changes["actual_minutes"] is not None:
                updated.actual_minutes = int(changes["actual_minutes"])  # type: ignore[arg-type]

        validate_task(updated)

        index = self.tasks.index(original)
        previous = list(self.tasks)
        self.tasks[index] = updated
        try:
            self.save()
        except Exception:
            self.tasks = previous
            raise
        return updated

    def mark_completed(self, task_id: str, actual_minutes: int | None = None) -> Task:
        """Mark a task finished today."""
        return self.update_task(
            task_id,
            status="Completed",
            completed_date=today_iso(),
            actual_minutes=actual_minutes,
        )

    def delete_task(self, task_id: str) -> Task:
        """Delete a task and persist the change."""
        task = self.get_task(task_id)
        previous = list(self.tasks)
        self.tasks.remove(task)
        try:
            self.save()
        except Exception:
            self.tasks = previous
            raise
        return task

    def search(
        self,
        query: str = "",
        *,
        status: str | None = None,
        category: str | None = None,
        priority: str | None = None,
        overdue_only: bool = False,
        due_soon_days: int | None = None,
    ) -> list[Task]:
        """Return tasks matching a keyword and optional filters."""
        from datetime import date, timedelta

        needle = (query or "").strip().lower()
        today = date.today()
        results: list[Task] = []

        for task in self.tasks:
            haystack = " ".join(
                [
                    task.task_id,
                    task.title,
                    task.description,
                    task.category,
                    task.priority,
                    task.status,
                    task.tags,
                ]
            ).lower()
            if needle and needle not in haystack:
                continue
            if status and task.status != status:
                continue
            if category and task.category != category:
                continue
            if priority and task.priority != priority:
                continue
            if overdue_only:
                try:
                    due = date.fromisoformat(task.due_date)
                except ValueError:
                    continue
                if task.status == "Completed" or due >= today:
                    continue
            if due_soon_days is not None:
                try:
                    due = date.fromisoformat(task.due_date)
                except ValueError:
                    continue
                if task.status == "Completed" or not (today <= due <= today + timedelta(days=due_soon_days)):
                    continue
            results.append(task)

        def sort_key(task: Task) -> tuple:
            return (
                task.due_date or "9999-12-31",
                PRIORITY_ORDER.get(task.priority, 9),
                STATUS_ORDER.get(task.status, 9),
                task.task_id,
            )

        return sorted(results, key=sort_key)

    def counts(self) -> dict[str, int]:
        """Return a small count summary."""
        return {
            "total": len(self.tasks),
            "pending": sum(task.status == "Pending" for task in self.tasks),
            "in_progress": sum(task.status == "In Progress" for task in self.tasks),
            "completed": sum(task.status == "Completed" for task in self.tasks),
        }

    def replace_all(self, tasks: list[Task]) -> None:
        """Replace the complete collection, mainly for seeding and tests."""
        for task in tasks:
            validate_task(task)
        previous = list(self.tasks)
        self.tasks = list(tasks)
        try:
            self.save()
        except Exception:
            self.tasks = previous
            raise

    @classmethod
    def from_csv(cls, path: Path) -> "TaskManager":
        return cls(CSVStorage(path))
