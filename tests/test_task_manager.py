from __future__ import annotations

import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from src.exceptions import TaskNotFoundError, ValidationError
from src.storage import CSVStorage
from src.task_manager import TaskManager


class TaskManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "tasks.csv"
        self.manager = TaskManager(CSVStorage(self.path))
        self.today = date.today()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def add(self, **overrides):
        values = {
            "title": "Test task",
            "due_date": (self.today + timedelta(days=3)).isoformat(),
            "category": "Work",
            "estimated_minutes": 30,
        }
        values.update(overrides)
        return self.manager.add_task(**values)

    def test_add_task_and_auto_priority(self):
        task = self.add()
        self.assertEqual(task.task_id, "T0001")
        self.assertEqual(task.priority, "Medium")
        self.assertEqual(task.priority_mode, "auto")
        self.assertEqual(task.status, "Pending")
        self.assertTrue(self.path.exists())

    def test_ids_increment(self):
        first = self.add()
        second = self.add(title="Second task")
        self.assertEqual(first.task_id, "T0001")
        self.assertEqual(second.task_id, "T0002")

    def test_empty_title_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.add(title="   ")

    def test_long_title_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.add(title="x" * 101)

    def test_invalid_date_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.add(due_date="2026-02-30")

    def test_due_date_before_created_date_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.add(
                created_date=self.today.isoformat(),
                due_date=(self.today - timedelta(days=1)).isoformat(),
            )

    def test_invalid_category_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.add(category="Unknown")

    def test_invalid_priority_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.add(priority="Urgent")

    def test_estimated_minutes_boundaries(self):
        low = self.add(title="One minute", estimated_minutes=1)
        high = self.add(title="One day", estimated_minutes=1440)
        self.assertEqual(low.estimated_minutes, 1)
        self.assertEqual(high.estimated_minutes, 1440)
        with self.assertRaises(ValidationError):
            self.add(title="Zero", estimated_minutes=0)
        with self.assertRaises(ValidationError):
            self.add(title="Too much", estimated_minutes=1441)

    def test_auto_priority_boundaries(self):
        cases = [
            (0, "High"),
            (1, "High"),
            (2, "High"),
            (3, "Medium"),
            (7, "Medium"),
            (8, "Low"),
        ]
        for offset, expected in cases:
            task = self.add(
                title=f"Due in {offset}",
                due_date=(self.today + timedelta(days=offset)).isoformat(),
            )
            self.assertEqual(task.priority, expected, f"offset={offset}")

    def test_manual_priority_is_preserved(self):
        task = self.add(priority="High", due_date=(self.today + timedelta(days=10)).isoformat())
        self.assertEqual(task.priority, "High")
        self.assertEqual(task.priority_mode, "manual")
        updated = self.manager.update_task(
            task.task_id,
            due_date=(self.today + timedelta(days=20)).isoformat(),
        )
        self.assertEqual(updated.priority, "High")

    def test_update_auto_priority_when_due_date_changes(self):
        task = self.add(due_date=(self.today + timedelta(days=10)).isoformat())
        self.assertEqual(task.priority, "Low")
        updated = self.manager.update_task(
            task.task_id,
            due_date=(self.today + timedelta(days=1)).isoformat(),
        )
        self.assertEqual(updated.priority, "High")

    def test_update_fields(self):
        task = self.add()
        updated = self.manager.update_task(
            task.task_id,
            title="Updated title",
            description="Updated description",
            category="Study",
            tags="exam;revision",
        )
        self.assertEqual(updated.title, "Updated title")
        self.assertEqual(updated.description, "Updated description")
        self.assertEqual(updated.category, "Study")
        self.assertEqual(updated.tags, "exam;revision")

    def test_mark_completed(self):
        task = self.add()
        completed = self.manager.mark_completed(task.task_id, actual_minutes=25)
        self.assertEqual(completed.status, "Completed")
        self.assertEqual(completed.completed_date, self.today.isoformat())
        self.assertEqual(completed.actual_minutes, 25)

    def test_mark_completed_defaults_actual_to_estimate(self):
        task = self.add(estimated_minutes=45)
        completed = self.manager.mark_completed(task.task_id)
        self.assertEqual(completed.actual_minutes, 45)

    def test_completed_task_requires_completion_date(self):
        with self.assertRaises(ValidationError):
            self.add(status="Completed", completed_date="")

    def test_completion_date_cannot_precede_creation(self):
        with self.assertRaises(ValidationError):
            self.add(
                created_date=(self.today - timedelta(days=5)).isoformat(),
                due_date=self.today.isoformat(),
                status="Completed",
                completed_date=(self.today - timedelta(days=6)).isoformat(),
            )

    def test_completion_date_cannot_be_future(self):
        with self.assertRaises(ValidationError):
            self.add(
                due_date=(self.today + timedelta(days=5)).isoformat(),
                status="Completed",
                completed_date=(self.today + timedelta(days=1)).isoformat(),
            )

    def test_delete_task(self):
        task = self.add()
        deleted = self.manager.delete_task(task.task_id)
        self.assertEqual(deleted.task_id, task.task_id)
        self.assertEqual(self.manager.counts()["total"], 0)
        with self.assertRaises(TaskNotFoundError):
            self.manager.get_task(task.task_id)

    def test_update_missing_task(self):
        with self.assertRaises(TaskNotFoundError):
            self.manager.update_task("T9999", title="Missing")

    def test_delete_missing_task(self):
        with self.assertRaises(TaskNotFoundError):
            self.manager.delete_task("T9999")

    def test_search_keyword_and_filters(self):
        self.add(title="Pandas revision", category="Study", tags="exam")
        self.add(title="Pay bill", category="Finance", priority="High")
        self.add(title="Morning walk", category="Health")

        self.assertEqual(len(self.manager.search("pandas")), 1)
        self.assertEqual(len(self.manager.search(status="Pending")), 3)
        self.assertEqual(len(self.manager.search(category="Finance")), 1)
        self.assertEqual(len(self.manager.search(priority="High")), 1)
        self.assertEqual(len(self.manager.search("no such task")), 0)

    def test_overdue_and_due_soon_filters(self):
        self.add(
            title="Overdue task",
            created_date=(self.today - timedelta(days=5)).isoformat(),
            due_date=(self.today - timedelta(days=1)).isoformat(),
        )
        self.add(title="Due soon", due_date=(self.today + timedelta(days=2)).isoformat())
        self.add(title="Later", due_date=(self.today + timedelta(days=20)).isoformat())
        self.assertEqual(len(self.manager.search(overdue_only=True)), 1)
        self.assertEqual(len(self.manager.search(due_soon_days=7)), 1)

    def test_persistence_round_trip(self):
        task = self.add(title="Persisted task")
        self.manager.mark_completed(task.task_id, actual_minutes=20)
        reloaded = TaskManager(CSVStorage(self.path))
        self.assertEqual(reloaded.counts()["total"], 1)
        stored = reloaded.get_task(task.task_id)
        self.assertEqual(stored.title, "Persisted task")
        self.assertEqual(stored.status, "Completed")
        self.assertEqual(stored.actual_minutes, 20)

    def test_tag_validation(self):
        with self.assertRaises(ValidationError):
            self.add(tags="one;two;three;four;five;six")
        with self.assertRaises(ValidationError):
            self.add(tags="bad/tag")
        task = self.add(tags="study,exam;study")
        self.assertEqual(task.tags, "study;exam")

    def test_actual_minutes_boundary(self):
        task = self.add(
            created_date=(self.today - timedelta(days=2)).isoformat(),
            due_date=self.today.isoformat(),
            status="Completed",
            completed_date=self.today.isoformat(),
            actual_minutes=0,
        )
        self.assertEqual(task.actual_minutes, 0)
        with self.assertRaises(ValidationError):
            self.add(
                created_date=(self.today - timedelta(days=2)).isoformat(),
                due_date=self.today.isoformat(),
                status="Completed",
                completed_date=self.today.isoformat(),
                actual_minutes=1441,
            )


if __name__ == "__main__":
    unittest.main()
