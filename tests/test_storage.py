from __future__ import annotations

import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from src.config import CSV_FIELDS
from src.models import Task, validate_task
from src.storage import CSVStorage


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "tasks.csv"
        self.storage = CSVStorage(self.path)
        self.today = date.today()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def make_task(self, task_id: str = "T0001") -> Task:
        return validate_task(
            Task(
                task_id=task_id,
                title="Storage task",
                category="Work",
                priority="Medium",
                priority_mode="manual",
                status="Pending",
                created_date=self.today.isoformat(),
                due_date=(self.today + timedelta(days=3)).isoformat(),
                estimated_minutes=30,
            )
        )

    def test_missing_file_is_created_with_header(self):
        tasks, errors = self.storage.load()
        self.assertEqual(tasks, [])
        self.assertEqual(errors, [])
        self.assertTrue(self.path.exists())
        self.assertEqual(self.path.read_text(encoding="utf-8").strip(), ",".join(CSV_FIELDS))

    def test_round_trip(self):
        task = self.make_task()
        self.storage.save([task])
        loaded, errors = self.storage.load()
        self.assertEqual(errors, [])
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].title, "Storage task")
        self.assertEqual(loaded[0].task_id, "T0001")

    def test_bad_row_is_skipped(self):
        header = ",".join(CSV_FIELDS)
        self.path.write_text(
            header
            + "\n"
            + "T0001,Good task,,Work,High,manual,Pending,"
            + self.today.isoformat()
            + ","
            + (self.today + timedelta(days=2)).isoformat()
            + ",,30,,work\n"
            + "T0002,Bad date,,Work,High,manual,Pending,not-a-date,"
            + (self.today + timedelta(days=2)).isoformat()
            + ",,30,,work\n",
            encoding="utf-8",
        )
        loaded, errors = self.storage.load()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].task_id, "T0001")
        self.assertEqual(len(errors), 1)
        self.assertIn("Row 3 skipped", errors[0])

    def test_backup_is_created_on_overwrite(self):
        self.storage.save([self.make_task()])
        self.storage.save([self.make_task(), self.make_task("T0002")])
        backup = self.path.with_name("tasks_backup.csv")
        self.assertTrue(backup.exists())
        self.assertIn("T0001", backup.read_text(encoding="utf-8"))

    def test_save_raw_rows(self):
        rows = [self.make_task().to_dict()]
        self.storage.save_raw_rows(rows)
        loaded, errors = self.storage.load()
        self.assertEqual(errors, [])
        self.assertEqual(len(loaded), 1)


if __name__ == "__main__":
    unittest.main()
