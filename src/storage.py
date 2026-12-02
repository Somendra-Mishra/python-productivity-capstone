"""CSV persistence with validation, backups and atomic writes."""

from __future__ import annotations

import csv
import logging
import os
import shutil
from pathlib import Path

from .config import CSV_FIELDS
from .exceptions import StorageError, ValidationError
from .models import Task, validate_task

logger = logging.getLogger(__name__)


class CSVStorage:
    """Read and write task records in a CSV file."""

    def __init__(self, path: Path):
        self.path = Path(path)

    def load(self) -> tuple[list[Task], list[str]]:
        """Load valid tasks and collect messages for invalid rows."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.save([])
            return [], []

        tasks: list[Task] = []
        errors: list[str] = []
        try:
            with self.path.open("r", encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                if not reader.fieldnames:
                    return [], ["CSV file has no header row."]
                for line_number, row in enumerate(reader, start=2):
                    try:
                        task = Task.from_dict(row)
                        validate_task(task)
                        tasks.append(task)
                    except (ValidationError, ValueError, TypeError) as exc:
                        message = f"Row {line_number} skipped: {exc}"
                        errors.append(message)
                        logger.warning(message)
        except OSError as exc:
            raise StorageError(f"Could not read task file: {self.path}") from exc

        return tasks, errors

    def save(self, tasks: list[Task]) -> None:
        """Validate and save all tasks atomically."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for task in tasks:
            validate_task(task)

        if self.path.exists() and self.path.stat().st_size > 0:
            backup_path = self.path.with_name(f"{self.path.stem}_backup.csv")
            try:
                shutil.copy2(self.path, backup_path)
            except OSError as exc:
                logger.warning("Could not create backup %s: %s", backup_path, exc)

        temp_path = self.path.with_name(f"{self.path.name}.tmp")
        try:
            with temp_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
                writer.writeheader()
                for task in tasks:
                    writer.writerow(task.to_dict())
            os.replace(temp_path, self.path)
        except OSError as exc:
            try:
                if temp_path.exists():
                    temp_path.unlink()
            except OSError:
                pass
            raise StorageError(f"Could not save task file: {self.path}") from exc

    def save_raw_rows(self, rows: list[dict[str, str]]) -> None:
        """Write already-serialised rows, used by sample-data generation."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_name(f"{self.path.name}.tmp")
        try:
            with temp_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
                writer.writeheader()
                for row in rows:
                    writer.writerow({field: row.get(field, "") for field in CSV_FIELDS})
            os.replace(temp_path, self.path)
        except OSError as exc:
            raise StorageError(f"Could not write CSV file: {self.path}") from exc
