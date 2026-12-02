"""Central configuration for the productivity management system."""

from __future__ import annotations

from pathlib import Path

APP_NAME = "Python Productivity Management System"
APP_VERSION = "1.0.0"

STUDENT_NAME = "Somendra Mishra"
STUDENT_ROLL = "2601060088"
STUDENT_COURSE = "BCA (AI & DS)"
STUDENT_SECTION = "C"
GITHUB_PROFILE = "https://github.com/Somendra-Mishra"

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
REPORTS_DIR = BASE_DIR / "reports"
EVIDENCE_DIR = BASE_DIR / "evidence"
DOCS_DIR = BASE_DIR / "docs"
SCREENSHOTS_DIR = DOCS_DIR / "screenshots"
LOGS_DIR = BASE_DIR / "logs"

ACTIVE_DATA_FILE = DATA_DIR / "tasks.csv"
SAMPLE_DATA_FILE = DATA_DIR / "sample_tasks.csv"
BACKUP_FILE = DATA_DIR / "tasks_backup.csv"
LOG_FILE = LOGS_DIR / "app.log"

CATEGORIES = ("Work", "Study", "Health", "Personal", "Finance", "Other")
PRIORITIES = ("High", "Medium", "Low")
STATUSES = ("Pending", "In Progress", "Completed")
PRIORITY_MODES = ("auto", "manual")

CSV_FIELDS = (
    "task_id",
    "title",
    "description",
    "category",
    "priority",
    "priority_mode",
    "status",
    "created_date",
    "due_date",
    "completed_date",
    "estimated_minutes",
    "actual_minutes",
    "tags",
)

DATE_FIELDS = ("created_date", "due_date", "completed_date")
NUMERIC_FIELDS = ("estimated_minutes", "actual_minutes")

PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}
STATUS_ORDER = {"Pending": 0, "In Progress": 1, "Completed": 2}


def ensure_directories() -> None:
    """Create all folders used by the application."""
    for directory in (
        DATA_DIR,
        CHARTS_DIR,
        REPORTS_DIR,
        EVIDENCE_DIR,
        SCREENSHOTS_DIR,
        DOCS_DIR,
        LOGS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
