from __future__ import annotations

import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from src.analytics import ProductivityAnalyzer
from src.charts import generate_all_charts
from src.models import Task, validate_task
from src.reports import write_reports


def task(
    task_id: str,
    *,
    category: str,
    priority: str,
    status: str,
    created_days_ago: int,
    due_offset: int,
    completed_days_ago: int | None = None,
    estimated: int = 30,
    actual: int | None = None,
    title: str = "Sample task",
) -> Task:
    today = date.today()
    value = Task(
        task_id=task_id,
        title=title,
        category=category,
        priority=priority,
        priority_mode="manual",
        status=status,
        created_date=(today - timedelta(days=created_days_ago)).isoformat(),
        due_date=(today + timedelta(days=due_offset)).isoformat(),
        completed_date=(today - timedelta(days=completed_days_ago)).isoformat()
        if completed_days_ago is not None
        else "",
        estimated_minutes=estimated,
        actual_minutes=actual,
    )
    return validate_task(value, today=today)


class AnalyticsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tasks = [
            task(
                "T0001",
                category="Work",
                priority="High",
                status="Completed",
                created_days_ago=10,
                due_offset=-5,
                completed_days_ago=6,
                estimated=60,
                actual=50,
                title="On-time completed task",
            ),
            task(
                "T0002",
                category="Work",
                priority="High",
                status="Completed",
                created_days_ago=10,
                due_offset=-6,
                completed_days_ago=4,
                estimated=30,
                actual=40,
                title="Late completed task",
            ),
            task(
                "T0003",
                category="Study",
                priority="Medium",
                status="Pending",
                created_days_ago=5,
                due_offset=-1,
                estimated=30,
                title="Overdue pending task",
            ),
            task(
                "T0004",
                category="Health",
                priority="Low",
                status="Pending",
                created_days_ago=0,
                due_offset=5,
                estimated=30,
                title="Future task",
            ),
        ]
        self.analyzer = ProductivityAnalyzer(tasks=self.tasks)

    def test_summary_metrics(self):
        summary = self.analyzer.summary()
        self.assertEqual(summary["total_tasks"], 4)
        self.assertEqual(summary["completed_tasks"], 2)
        self.assertEqual(summary["completion_rate"], 50.0)
        self.assertEqual(summary["overdue_tasks"], 1)
        self.assertEqual(summary["overdue_rate"], 25.0)
        self.assertEqual(summary["on_time_completed"], 1)
        self.assertEqual(summary["late_completed"], 1)
        self.assertEqual(summary["on_time_rate"], 50.0)
        self.assertEqual(summary["avg_turnaround_days"], 5.0)
        self.assertEqual(summary["avg_actual_minutes"], 45.0)
        self.assertEqual(summary["estimated_hours"], 2.5)
        self.assertEqual(summary["actual_hours"], 1.5)
        self.assertEqual(summary["productivity_score"], 55.0)

    def test_category_summary(self):
        categories = self.analyzer.category_summary().set_index("Category")
        self.assertEqual(categories.loc["Work", "Total"], 2)
        self.assertEqual(categories.loc["Work", "Completed"], 2)
        self.assertEqual(categories.loc["Work", "Completion Rate %"], 100.0)
        self.assertEqual(categories.loc["Study", "Overdue"], 1)
        self.assertEqual(categories.loc["Health", "Total"], 1)

    def test_priority_summary(self):
        priorities = self.analyzer.priority_summary().set_index("Priority")
        self.assertEqual(priorities.loc["High", "Total"], 2)
        self.assertEqual(priorities.loc["High", "Completed"], 2)
        self.assertEqual(priorities.loc["Medium", "Pending"], 1)
        self.assertEqual(priorities.loc["Low", "Pending"], 1)

    def test_weekly_trend(self):
        weekly = self.analyzer.weekly_trend()
        self.assertFalse(weekly.empty)
        self.assertEqual(list(weekly.columns), ["Week", "Created", "Completed"])
        self.assertGreaterEqual(int(weekly["Created"].sum()), 4)
        self.assertEqual(int(weekly["Completed"].sum()), 2)

    def test_insights_are_meaningful(self):
        messages = self.analyzer.insights()
        joined = " ".join(messages)
        self.assertIn("Completion rate is 50.0%", joined)
        self.assertIn("On-time completion rate is 50.0%", joined)
        self.assertIn("Work has the highest completion rate", joined)

    def test_empty_analysis_is_safe(self):
        empty = ProductivityAnalyzer(tasks=[])
        summary = empty.summary()
        self.assertEqual(summary["total_tasks"], 0)
        self.assertEqual(summary["productivity_score"], 0.0)
        self.assertEqual(len(empty.insights()), 1)
        self.assertTrue(empty.category_summary().shape[0] >= 6)
        self.assertTrue(empty.weekly_trend().empty)

    def test_charts_and_reports_are_generated(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            charts = generate_all_charts(self.analyzer, directory / "charts")
            self.assertEqual(len(charts), 5)
            for path in charts.values():
                self.assertTrue(path.exists())
                self.assertGreater(path.stat().st_size, 1000)

            reports = write_reports(self.analyzer, charts, directory / "reports")
            self.assertTrue(reports["summary"].exists())
            self.assertTrue(reports["insights"].exists())
            self.assertTrue(reports["dashboard"].exists())
            self.assertIn(
                "OVERALL PRODUCTIVITY METRICS",
                reports["summary"].read_text(encoding="utf-8"),
            )
            dashboard = reports["dashboard"].read_text(encoding="utf-8")
            self.assertIn("Python Productivity Management System", dashboard)
            self.assertIn("data:image/png;base64", dashboard)

    def test_empty_charts_are_generated_without_crashing(self):
        empty = ProductivityAnalyzer(tasks=[])
        with tempfile.TemporaryDirectory() as temp:
            charts = generate_all_charts(empty, Path(temp))
            self.assertEqual(len(charts), 5)
            for path in charts.values():
                self.assertTrue(path.exists())


if __name__ == "__main__":
    unittest.main()
