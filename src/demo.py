"""Scripted demonstrations used for evidence and manual verification."""

from __future__ import annotations

import tempfile
from datetime import date, timedelta
from pathlib import Path

from .analytics import ProductivityAnalyzer
from .charts import generate_all_charts
from .exceptions import ProductivityError
from .models import auto_priority
from .storage import CSVStorage
from .task_manager import TaskManager


def _line(title: str) -> None:
    print()
    print("=" * 74)
    print(title)
    print("=" * 74)


def _case(label: str, action) -> None:
    try:
        action()
        print(f"[PASS] {label}")
    except ProductivityError as exc:
        print(f"[HANDLED] {label} -> {exc}")
    except Exception as exc:  # pragma: no cover - defensive demonstration
        print(f"[UNEXPECTED] {label} -> {type(exc).__name__}: {exc}")


def _invalid_cases(manager: TaskManager) -> None:
    _line("VALIDATION AND EXCEPTION-HANDLING DEMONSTRATION")

    _case(
        "Empty title is rejected",
        lambda: manager.add_task(title="", due_date=date.today().isoformat()),
    )
    _case(
        "Invalid date format is rejected",
        lambda: manager.add_task(title="Bad date task", due_date="2026-02-30"),
    )
    _case(
        "Invalid category is rejected",
        lambda: manager.add_task(
            title="Bad category task",
            due_date=date.today().isoformat(),
            category="Unknown",
        ),
    )
    _case(
        "Estimated minutes below boundary is rejected",
        lambda: manager.add_task(
            title="Too short task",
            due_date=date.today().isoformat(),
            estimated_minutes=0,
        ),
    )
    _case(
        "Estimated minutes above boundary is rejected",
        lambda: manager.add_task(
            title="Too long task",
            due_date=date.today().isoformat(),
            estimated_minutes=1441,
        ),
    )
    _case(
        "Completed task without completion date is rejected",
        lambda: manager.add_task(
            title="Incomplete completion data",
            due_date=date.today().isoformat(),
            status="Completed",
        ),
    )
    _case("Missing task update is handled", lambda: manager.update_task("T9999", title="X"))
    _case("Missing task delete is handled", lambda: manager.delete_task("T9999"))

    print("\nAuto-priority boundary rules:")
    for offset in (0, 1, 2, 3, 7, 8):
        due = (date.today() + timedelta(days=offset)).isoformat()
        print(f"  Due in {offset:>2} day(s) -> {auto_priority(due)}")

    print("\nBoundary values that are accepted:")
    for minutes in (1, 1440):
        task = manager.add_task(
            title=f"Boundary task {minutes} minutes",
            due_date=(date.today() + timedelta(days=3)).isoformat(),
            estimated_minutes=minutes,
            category="Other",
        )
        print(f"  [PASS] {minutes} minutes accepted as {task.task_id}")


def _corrupt_csv_demo(directory: Path) -> None:
    _line("CORRUPTED CSV ROW HANDLING")
    bad_path = directory / "corrupt_tasks.csv"
    bad_path.write_text(
        "task_id,title,description,category,priority,priority_mode,status,"
        "created_date,due_date,completed_date,estimated_minutes,actual_minutes,tags\n"
        "T0001,Valid task,,Work,High,manual,Pending,2026-01-01,2026-01-05,,30,,work\n"
        "T0002,Bad task,,Work,High,manual,Pending,not-a-date,2026-01-05,,30,,work\n",
        encoding="utf-8",
    )
    tasks, errors = CSVStorage(bad_path).load()
    print(f"Loaded valid rows: {len(tasks)}")
    for error in errors:
        print(f"[HANDLED] {error}")


def run_validation_demo() -> None:
    """Show invalid and boundary inputs without touching active data."""
    with tempfile.TemporaryDirectory(prefix="productivity_validation_") as temp:
        directory = Path(temp)
        manager = TaskManager(CSVStorage(directory / "validation_tasks.csv"))
        _invalid_cases(manager)
        _corrupt_csv_demo(directory)
        print("\nValidation demo completed. Active task data was not modified.")


def run_scripted_demo() -> None:
    """Run a complete scripted walkthrough and print an evidence trace."""
    _line("SCRIPTED APPLICATION WALKTHROUGH")
    with tempfile.TemporaryDirectory(prefix="productivity_demo_") as temp:
        directory = Path(temp)
        manager = TaskManager(CSVStorage(directory / "demo_tasks.csv"))
        today = date.today()

        print("\nSTEP 1: Add tasks with automatic priority")
        first = manager.add_task(
            title="Review capstone report",
            description="Check Phase 1 to Phase 5 requirements.",
            category="Work",
            due_date=(today + timedelta(days=1)).isoformat(),
            estimated_minutes=90,
            tags="capstone;report",
        )
        second = manager.add_task(
            title="Revise pandas notes",
            category="Study",
            due_date=(today + timedelta(days=5)).isoformat(),
            estimated_minutes=60,
            tags="pandas;revision",
        )
        third = manager.add_task(
            title="Morning walk",
            category="Health",
            due_date=(today + timedelta(days=10)).isoformat(),
            estimated_minutes=30,
            tags="health",
        )
        fourth = manager.add_task(
            title="Pay internet bill",
            category="Finance",
            priority="High",
            due_date=(today + timedelta(days=2)).isoformat(),
            estimated_minutes=15,
            tags="finance;bill",
        )
        fifth = manager.add_task(
            title="Update CV",
            category="Personal",
            due_date=(today - timedelta(days=1)).isoformat(),
            estimated_minutes=45,
            created_date=(today - timedelta(days=7)).isoformat(),
            tags="career",
        )
        for task in (first, second, third, fourth, fifth):
            print(f"  Added {task.task_id}: {task.title} [{task.priority}, {task.status}]")

        print("\nSTEP 2: Display all tasks")
        from .display import task_table

        print(task_table(manager.search()))

        print("\nSTEP 3: Search for 'pandas'")
        print(task_table(manager.search("pandas")))

        print("\nSTEP 4: Update a task")
        updated = manager.update_task(second.task_id, due_date=(today + timedelta(days=3)).isoformat())
        print(f"  {updated.task_id} due date changed to {updated.due_date}; auto priority is {updated.priority}.")

        print("\nSTEP 5: Mark a task complete")
        completed = manager.mark_completed(first.task_id, actual_minutes=75)
        print(f"  {completed.task_id} completed on {completed.completed_date} with {completed.actual_minutes} actual minutes.")

        print("\nSTEP 6: Delete a task")
        deleted = manager.delete_task(fourth.task_id)
        print(f"  Deleted {deleted.task_id}: {deleted.title}")

        print("\nSTEP 7: Task counts")
        for key, value in manager.counts().items():
            print(f"  {key.replace('_', ' ').title()}: {value}")

        print("\nSTEP 8: Productivity analysis")
        analyzer = ProductivityAnalyzer(tasks=manager.tasks)
        summary = analyzer.summary()
        print(f"  Completion rate: {summary['completion_rate']}%")
        print(f"  On-time rate: {summary['on_time_rate']}%")
        print(f"  Overdue tasks: {summary['overdue_tasks']}")
        print(f"  Productivity score: {summary['productivity_score']}/100")
        print("\n  Insights:")
        for insight in analyzer.insights():
            print(f"  - {insight}")

        charts = generate_all_charts(analyzer, directory / "charts")
        print(f"\n  Charts generated: {len(charts)}")
        for title, path in charts.items():
            print(f"  - {title}: {path.name}")

        _invalid_cases(manager)
        _corrupt_csv_demo(directory)

        print("\nScripted demo completed. Active task data was not modified.")
