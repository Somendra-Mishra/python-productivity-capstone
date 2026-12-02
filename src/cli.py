"""Command-line interface for the productivity management system."""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
from datetime import date, timedelta

from .analytics import ProductivityAnalyzer
from .charts import generate_all_charts
from .config import (
    ACTIVE_DATA_FILE,
    APP_NAME,
    APP_VERSION,
    BASE_DIR,
    CATEGORIES,
    CHARTS_DIR,
    GITHUB_PROFILE,
    LOG_FILE,
    PRIORITIES,
    REPORTS_DIR,
    SAMPLE_DATA_FILE,
    STATUSES,
    STUDENT_COURSE,
    STUDENT_NAME,
    STUDENT_ROLL,
    STUDENT_SECTION,
    ensure_directories,
)
from .demo import run_scripted_demo, run_validation_demo
from .display import summary_table, task_table
from .exceptions import ProductivityError, ValidationError
from .models import parse_iso_date, today_iso
from .reports import write_reports
from .sample_data import seed_active_data, write_sample_file
from .storage import CSVStorage
from .task_manager import TaskManager

logger = logging.getLogger(__name__)


def configure_logging() -> None:
    """Configure file logging once."""
    ensure_directories()
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        encoding="utf-8",
    )


def load_manager() -> TaskManager:
    return TaskManager(CSVStorage(ACTIVE_DATA_FILE))


def _header() -> None:
    print()
    print("=" * 78)
    print(f"  {APP_NAME} v{APP_VERSION}")
    print(f"  {STUDENT_NAME} | Roll {STUDENT_ROLL} | {STUDENT_COURSE} - Section {STUDENT_SECTION}")
    print(f"  {GITHUB_PROFILE}")
    print("=" * 78)


def _pause() -> None:
    try:
        input("\nPress Enter to continue...")
    except (EOFError, KeyboardInterrupt):
        print()


def _ask_text(
    label: str,
    *,
    required: bool = True,
    max_len: int | None = None,
    default: str | None = None,
) -> str:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"{label}{suffix}: ").strip()
        if not raw and default is not None:
            raw = default
        if not raw:
            if required:
                print("[ERROR] This field is required.")
                continue
            return ""
        if max_len is not None and len(raw) > max_len:
            print(f"[ERROR] Maximum {max_len} characters allowed.")
            continue
        return raw


def _ask_choice(
    label: str,
    choices: tuple[str, ...],
    *,
    default: str | None = None,
    allow_blank: bool = False,
) -> str:
    print(f"{label}:")
    for index, choice in enumerate(choices, start=1):
        print(f"  {index}. {choice}")
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"Choice{suffix}: ").strip()
        if not raw:
            if default is not None:
                return default
            if allow_blank:
                return ""
            print("[ERROR] Please choose an option.")
            continue
        if raw.isdigit():
            index = int(raw)
            if 1 <= index <= len(choices):
                return choices[index - 1]
        for choice in choices:
            if raw.lower() == choice.lower():
                return choice
        print(f"[ERROR] Choose a number from 1 to {len(choices)} or type the option name.")


def _ask_priority(*, default: str | None = None, allow_keep: bool = False) -> str:
    print("Priority:")
    for index, priority in enumerate(PRIORITIES, start=1):
        print(f"  {index}. {priority}")
    if allow_keep:
        print("  Type 'auto' to recalculate from the due date.")
        suffix = f" [{default}]" if default is not None else " [keep]"
    else:
        print("  Press Enter to use automatic priority.")
        suffix = ""
    while True:
        raw = input(f"Choice{suffix}: ").strip()
        if not raw:
            if allow_keep:
                return ""
            return ""
        if raw.lower() == "auto":
            return "auto"
        if raw.isdigit():
            index = int(raw)
            if 1 <= index <= len(PRIORITIES):
                return PRIORITIES[index - 1]
        for priority in PRIORITIES:
            if raw.lower() == priority.lower():
                return priority
        print("[ERROR] Choose High, Medium, Low or auto.")


def _ask_date(
    label: str,
    *,
    default: str | None = None,
    allow_blank: bool = False,
) -> str:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"{label} (YYYY-MM-DD){suffix}: ").strip()
        if not raw and default is not None:
            raw = default
        if not raw and allow_blank:
            return ""
        try:
            parse_iso_date(raw, label)
            return raw
        except ValidationError as exc:
            print(f"[ERROR] {exc}")


def _ask_int(
    label: str,
    minimum: int,
    maximum: int,
    *,
    default: int | None = None,
    allow_blank: bool = False,
) -> int | None:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"{label} ({minimum}-{maximum}){suffix}: ").strip()
        if not raw and default is not None:
            return default
        if not raw and allow_blank:
            return None
        try:
            value = int(raw)
        except ValueError:
            print("[ERROR] Enter a whole number.")
            continue
        if not minimum <= value <= maximum:
            print(f"[ERROR] Value must be between {minimum} and {maximum}.")
            continue
        return value


def _confirm(label: str) -> bool:
    return input(f"{label} [y/N]: ").strip().lower() in {"y", "yes"}


def _handle_error(exc: Exception) -> None:
    if isinstance(exc, ProductivityError):
        print(f"\n[ERROR] {exc}")
    else:
        logger.exception("Unexpected error")
        print("\n[ERROR] An unexpected error occurred. See logs/app.log for details.")


def add_task_flow(manager: TaskManager) -> None:
    print("\n--- Add Task ---")
    try:
        title = _ask_text("Title", max_len=100)
        description = _ask_text("Description (optional)", required=False, max_len=300)
        category = _ask_choice("Category", CATEGORIES, default="Other")
        priority = _ask_priority()
        created_date = _ask_date("Created date", default=today_iso())
        due_date = _ask_date("Due date", default=(date.today() + timedelta(days=3)).isoformat())
        estimated = _ask_int("Estimated minutes", 1, 1440, default=30)
        tags = _ask_text("Tags (semicolon-separated, optional)", required=False, max_len=200)
        status = _ask_choice("Status", STATUSES, default="Pending")

        completed_date = ""
        actual_minutes: int | None = None
        if status == "Completed":
            completed_date = _ask_date("Completed date", default=today_iso())
            actual_minutes = _ask_int(
                "Actual minutes",
                0,
                1440,
                default=estimated if estimated is not None else 30,
            )

        task = manager.add_task(
            title=title,
            description=description,
            category=category,
            priority=priority,
            due_date=due_date,
            estimated_minutes=int(estimated or 30),
            tags=tags,
            status=status,
            completed_date=completed_date,
            actual_minutes=actual_minutes,
            created_date=created_date,
        )
        print("\n[SUCCESS] Task added.")
        print(task_table([task]))
    except ProductivityError as exc:
        _handle_error(exc)


def view_tasks_flow(manager: TaskManager) -> None:
    while True:
        print("\n--- View / Search Tasks ---")
        print("1. Show all tasks")
        print("2. Search by keyword")
        print("3. Filter by status")
        print("4. Filter by category")
        print("5. Show overdue tasks")
        print("6. Show tasks due in the next 7 days")
        print("7. Back")
        choice = input("Choice: ").strip()
        if choice == "7":
            return
        try:
            if choice == "1":
                tasks = manager.search()
            elif choice == "2":
                query = _ask_text("Keyword", required=False)
                tasks = manager.search(query=query)
            elif choice == "3":
                status = _ask_choice("Status", STATUSES, allow_blank=True)
                tasks = manager.search(status=status or None)
            elif choice == "4":
                category = _ask_choice("Category", CATEGORIES, allow_blank=True)
                tasks = manager.search(category=category or None)
            elif choice == "5":
                tasks = manager.search(overdue_only=True)
            elif choice == "6":
                tasks = manager.search(due_soon_days=7)
            else:
                print("[ERROR] Choose a valid option.")
                continue
            print()
            print(task_table(tasks))
            print(f"\n{len(tasks)} task(s) shown.")
        except ProductivityError as exc:
            _handle_error(exc)
        _pause()


def update_task_flow(manager: TaskManager) -> None:
    print("\n--- Update Task ---")
    try:
        task_id = _ask_text("Task ID")
        task = manager.get_task(task_id)
    except ProductivityError as exc:
        _handle_error(exc)
        return

    print(task_table([task]))
    while True:
        print("\nWhat would you like to update?")
        print("1. Title")
        print("2. Description")
        print("3. Category")
        print("4. Priority")
        print("5. Due date")
        print("6. Estimated minutes")
        print("7. Status")
        print("8. Tags")
        print("9. Back")
        choice = input("Choice: ").strip()
        if choice == "9":
            return
        try:
            if choice == "1":
                value = _ask_text("New title", max_len=100)
                manager.update_task(task.task_id, title=value)
            elif choice == "2":
                value = _ask_text("New description (blank clears it)", required=False, max_len=300)
                manager.update_task(task.task_id, description=value)
            elif choice == "3":
                value = _ask_choice("New category", CATEGORIES, default=task.category)
                manager.update_task(task.task_id, category=value)
            elif choice == "4":
                value = _ask_priority(default=task.priority, allow_keep=True)
                if value:
                    manager.update_task(task.task_id, priority=value)
                else:
                    print("Priority left unchanged.")
                    continue
            elif choice == "5":
                value = _ask_date("New due date", default=task.due_date)
                manager.update_task(task.task_id, due_date=value)
            elif choice == "6":
                value = _ask_int("New estimated minutes", 1, 1440, default=task.estimated_minutes)
                manager.update_task(task.task_id, estimated_minutes=int(value or 30))
            elif choice == "7":
                value = _ask_choice("New status", STATUSES, default=task.status)
                if value == "Completed":
                    completed_date = _ask_date(
                        "Completed date",
                        default=task.completed_date or today_iso(),
                    )
                    actual = _ask_int(
                        "Actual minutes",
                        0,
                        1440,
                        default=task.actual_minutes if task.actual_minutes is not None else task.estimated_minutes,
                    )
                    manager.update_task(
                        task.task_id,
                        status=value,
                        completed_date=completed_date,
                        actual_minutes=actual,
                    )
                else:
                    manager.update_task(task.task_id, status=value)
            elif choice == "8":
                value = _ask_text("New tags (blank clears them)", required=False, max_len=200)
                manager.update_task(task.task_id, tags=value)
            else:
                print("[ERROR] Choose a valid option.")
                continue

            task = manager.get_task(task.task_id)
            print("\n[SUCCESS] Task updated.")
            print(task_table([task]))
        except ProductivityError as exc:
            _handle_error(exc)
        _pause()


def complete_task_flow(manager: TaskManager) -> None:
    print("\n--- Mark Task Complete ---")
    try:
        task_id = _ask_text("Task ID")
        task = manager.get_task(task_id)
        print(task_table([task]))
        if not _confirm("Mark this task as completed?"):
            print("Cancelled.")
            return
        actual = _ask_int("Actual minutes", 0, 1440, default=task.estimated_minutes)
        completed = manager.mark_completed(task.task_id, actual_minutes=int(actual or 0))
        print("\n[SUCCESS] Task completed.")
        print(task_table([completed]))
    except ProductivityError as exc:
        _handle_error(exc)


def delete_task_flow(manager: TaskManager) -> None:
    print("\n--- Delete Task ---")
    try:
        task_id = _ask_text("Task ID")
        task = manager.get_task(task_id)
        print(task_table([task]))
        if not _confirm("Delete this task permanently?"):
            print("Cancelled.")
            return
        manager.delete_task(task.task_id)
        print(f"\n[SUCCESS] Deleted {task.task_id}: {task.title}")
    except ProductivityError as exc:
        _handle_error(exc)


def generate_analysis(manager: TaskManager, *, interactive: bool = True) -> None:
    analyzer = ProductivityAnalyzer(tasks=manager.tasks)
    metrics = analyzer.summary()
    print("\n--- Productivity Analysis ---")
    print(summary_table(metrics))
    print("\nCategory Summary:")
    print(analyzer.category_summary().to_string(index=False))
    print("\nPriority Summary:")
    print(analyzer.priority_summary().to_string(index=False))
    print("\nWeekly Trend:")
    weekly = analyzer.weekly_trend()
    if weekly.empty:
        print("No weekly data available.")
    else:
        display = weekly.copy()
        display["Week"] = display["Week"].dt.strftime("%d %b %Y")
        print(display.to_string(index=False))
    print("\nInsights:")
    for insight in analyzer.insights():
        print(f"- {insight}")

    charts = generate_all_charts(analyzer, CHARTS_DIR)
    reports = write_reports(analyzer, charts, REPORTS_DIR)
    print("\nCharts generated:")
    for title, path in charts.items():
        print(f"- {title}: {path}")
    print("\nReports generated:")
    for label, path in reports.items():
        print(f"- {label}: {path}")
    if interactive:
        _pause()


def run_tests() -> int:
    print("\nRunning automated test suite...\n")
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=BASE_DIR,
        check=False,
    )
    return result.returncode


def seed_data() -> None:
    sample_path = write_sample_file(SAMPLE_DATA_FILE)
    active_path = seed_active_data(ACTIVE_DATA_FILE)
    print(f"[SUCCESS] Sample dataset written to {sample_path}")
    print(f"[SUCCESS] Active dataset reset with deterministic sample data: {active_path}")
    print("Run 'python main.py' to start the interactive application.")


def interactive_menu(manager: TaskManager) -> None:
    _header()
    if manager.load_errors:
        print(f"[WARNING] {len(manager.load_errors)} invalid row(s) were skipped while loading.")
        for message in manager.load_errors[:3]:
            print(f"  - {message}")
    counts = manager.counts()
    print(
        f"Loaded {counts['total']} task(s): "
        f"{counts['pending']} pending, {counts['in_progress']} in progress, "
        f"{counts['completed']} completed."
    )
    if counts["total"] == 0:
        print("No tasks found. Run 'python main.py --seed' to load sample data.")

    while True:
        print("\n--- Main Menu ---")
        print("1. Add task")
        print("2. View / search tasks")
        print("3. Update task")
        print("4. Mark task complete")
        print("5. Delete task")
        print("6. Productivity analysis and charts")
        print("7. Validation / exception-handling demo")
        print("8. Run automated tests")
        print("9. Exit")
        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                add_task_flow(manager)
            elif choice == "2":
                view_tasks_flow(manager)
            elif choice == "3":
                update_task_flow(manager)
            elif choice == "4":
                complete_task_flow(manager)
            elif choice == "5":
                delete_task_flow(manager)
            elif choice == "6":
                generate_analysis(manager)
            elif choice == "7":
                run_validation_demo()
                _pause()
            elif choice == "8":
                run_tests()
                _pause()
            elif choice == "9":
                print("\nGoodbye. Keep tracking your productivity.")
                return
            else:
                print("[ERROR] Choose a number from 1 to 9.")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            return
        except Exception as exc:  # pragma: no cover - safety net for interactive use
            _handle_error(exc)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=f"{APP_NAME} - task management, analysis and visualization.",
    )
    parser.add_argument("--seed", action="store_true", help="Reset data with deterministic sample records.")
    parser.add_argument("--analyze", action="store_true", help="Generate metrics, charts and reports without the menu.")
    parser.add_argument("--demo", action="store_true", help="Run a scripted demonstration and print an evidence trace.")
    parser.add_argument(
        "--validate-demo",
        action="store_true",
        help="Run invalid and boundary input demonstrations.",
    )
    parser.add_argument("--test", action="store_true", help="Run the automated unittest suite.")
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_logging()
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.seed:
            seed_data()
            return 0
        if args.demo:
            run_scripted_demo()
            return 0
        if args.validate_demo:
            run_validation_demo()
            return 0
        if args.test:
            return run_tests()

        manager = load_manager()
        if args.analyze:
            generate_analysis(manager, interactive=False)
            return 0
        interactive_menu(manager)
        return 0
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        return 130
    except EOFError:
        print("\nInput stream closed. Goodbye.")
        return 0
    except ProductivityError as exc:
        logger.exception("Application error")
        print(f"[ERROR] {exc}")
        return 1
    except Exception as exc:  # pragma: no cover - last-resort handler
        logger.exception("Unexpected application error")
        print(f"[ERROR] Unexpected error: {type(exc).__name__}: {exc}")
        print("See logs/app.log for the full traceback.")
        return 1
