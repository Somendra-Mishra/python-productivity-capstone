"""Pandas-based productivity analysis and insight generation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import (
    ACTIVE_DATA_FILE,
    CATEGORIES,
    CSV_FIELDS,
    DATE_FIELDS,
    NUMERIC_FIELDS,
    PRIORITIES,
)
from .exceptions import AnalysisError
from .models import Task


def _percent(numerator: int | float, denominator: int | float) -> float:
    if not denominator:
        return 0.0
    return round((float(numerator) / float(denominator)) * 100, 1)


def _hours(minutes: pd.Series) -> float:
    return round(float(minutes.fillna(0).sum()) / 60, 1)


class ProductivityAnalyzer:
    """Load task data and calculate productivity metrics."""

    def __init__(
        self,
        tasks: list[Task] | None = None,
        csv_path: Path | None = None,
    ):
        if tasks is None:
            source = Path(csv_path or ACTIVE_DATA_FILE)
            if source.exists():
                try:
                    frame = pd.read_csv(source, dtype=str, keep_default_na=False)
                except Exception as exc:  # pragma: no cover - pandas-specific
                    raise AnalysisError(f"Could not read analysis data: {source}") from exc
            else:
                frame = pd.DataFrame(columns=CSV_FIELDS)
        else:
            frame = pd.DataFrame([task.to_dict() for task in tasks])

        self.df = self._prepare(frame)

    @staticmethod
    def _prepare(frame: pd.DataFrame) -> pd.DataFrame:
        working = frame.copy()
        for column in CSV_FIELDS:
            if column not in working.columns:
                working[column] = ""

        working = working[list(CSV_FIELDS)].copy()
        for column in DATE_FIELDS:
            working[column] = pd.to_datetime(working[column], errors="coerce")
        for column in NUMERIC_FIELDS:
            working[column] = pd.to_numeric(working[column], errors="coerce").fillna(0).astype(int)

        for column in ("task_id", "title", "description", "category", "priority", "status", "tags"):
            working[column] = working[column].fillna("").astype(str)

        return working

    def summary(self) -> dict[str, float | int]:
        """Return the headline productivity metrics."""
        total = len(self.df)
        if total == 0:
            return {
                "total_tasks": 0,
                "completed_tasks": 0,
                "pending_tasks": 0,
                "in_progress_tasks": 0,
                "completion_rate": 0.0,
                "overdue_tasks": 0,
                "overdue_rate": 0.0,
                "on_time_completed": 0,
                "late_completed": 0,
                "on_time_rate": 0.0,
                "avg_turnaround_days": 0.0,
                "avg_actual_minutes": 0.0,
                "estimated_hours": 0.0,
                "actual_hours": 0.0,
                "productivity_score": 0.0,
            }

        today = pd.Timestamp.today().normalize()
        completed_mask = self.df["status"] == "Completed"
        completed = self.df[completed_mask]
        pending_mask = self.df["status"] == "Pending"
        in_progress_mask = self.df["status"] == "In Progress"

        overdue_mask = (
            self.df["due_date"].notna()
            & (self.df["due_date"] < today)
            & (~completed_mask)
        )
        on_time_mask = (
            completed_mask
            & self.df["completed_date"].notna()
            & self.df["due_date"].notna()
            & (self.df["completed_date"] <= self.df["due_date"])
        )
        late_mask = (
            completed_mask
            & self.df["completed_date"].notna()
            & self.df["due_date"].notna()
            & (self.df["completed_date"] > self.df["due_date"])
        )

        completion_rate = _percent(int(completed_mask.sum()), total)
        on_time_completed = int(on_time_mask.sum())
        late_completed = int(late_mask.sum())
        on_time_rate = _percent(on_time_completed, int(completed_mask.sum()))
        overdue_rate = _percent(int(overdue_mask.sum()), total)

        turnaround = (
            completed["completed_date"] - completed["created_date"]
        ).dt.days.dropna()

        score = round(
            0.45 * completion_rate
            + 0.35 * on_time_rate
            + 0.20 * max(0.0, 100.0 - overdue_rate),
            1,
        )

        return {
            "total_tasks": total,
            "completed_tasks": int(completed_mask.sum()),
            "pending_tasks": int(pending_mask.sum()),
            "in_progress_tasks": int(in_progress_mask.sum()),
            "completion_rate": completion_rate,
            "overdue_tasks": int(overdue_mask.sum()),
            "overdue_rate": overdue_rate,
            "on_time_completed": on_time_completed,
            "late_completed": late_completed,
            "on_time_rate": on_time_rate,
            "avg_turnaround_days": round(float(turnaround.mean()), 1) if not turnaround.empty else 0.0,
            "avg_actual_minutes": round(float(completed["actual_minutes"].mean()), 1) if not completed.empty else 0.0,
            "estimated_hours": _hours(self.df["estimated_minutes"]),
            "actual_hours": _hours(completed["actual_minutes"]),
            "productivity_score": score,
        }

    def category_summary(self) -> pd.DataFrame:
        """Return one row of statistics for every category."""
        today = pd.Timestamp.today().normalize()
        rows: list[dict[str, object]] = []

        for category in CATEGORIES:
            group = self.df[self.df["category"] == category]
            total = len(group)
            completed = group[group["status"] == "Completed"]
            completed_count = len(completed)
            on_time = (
                (completed["completed_date"].notna())
                & (completed["due_date"].notna())
                & (completed["completed_date"] <= completed["due_date"])
            ).sum()
            overdue = (
                group["due_date"].notna()
                & (group["due_date"] < today)
                & (group["status"] != "Completed")
            ).sum()
            rows.append(
                {
                    "Category": category,
                    "Total": total,
                    "Completed": completed_count,
                    "Completion Rate %": _percent(completed_count, total),
                    "On-time %": _percent(int(on_time), completed_count),
                    "Overdue": int(overdue),
                    "Estimated Hours": _hours(group["estimated_minutes"]),
                    "Actual Hours": _hours(completed["actual_minutes"]),
                    "Avg Actual Min": (
                        round(float(completed["actual_minutes"].mean()), 1)
                        if completed_count
                        else 0.0
                    ),
                }
            )

        return pd.DataFrame(rows)

    def priority_summary(self) -> pd.DataFrame:
        """Return task-status counts for every priority level."""
        rows: list[dict[str, object]] = []
        for priority in PRIORITIES:
            group = self.df[self.df["priority"] == priority]
            total = len(group)
            completed_count = int((group["status"] == "Completed").sum())
            rows.append(
                {
                    "Priority": priority,
                    "Total": total,
                    "Pending": int((group["status"] == "Pending").sum()),
                    "In Progress": int((group["status"] == "In Progress").sum()),
                    "Completed": completed_count,
                    "Completion Rate %": _percent(completed_count, total),
                }
            )
        return pd.DataFrame(rows)

    def weekly_trend(self) -> pd.DataFrame:
        """Return weekly created and completed task counts."""
        completed = self.df.dropna(subset=["completed_date"])
        created = self.df.dropna(subset=["created_date"])

        def monday_of(series: pd.Series) -> pd.Series:
            """Return the Monday that starts each date's calendar week."""
            return series.dt.normalize() - pd.to_timedelta(series.dt.weekday, unit="D")

        series: dict[str, pd.Series] = {}
        if not created.empty:
            series["Created"] = monday_of(created["created_date"]).value_counts().sort_index()
        if not completed.empty:
            series["Completed"] = monday_of(completed["completed_date"]).value_counts().sort_index()

        if not series:
            return pd.DataFrame(columns=["Week", "Created", "Completed"])

        weekly = pd.concat(series, axis=1).fillna(0).astype(int).sort_index()
        full_index = pd.date_range(weekly.index.min(), weekly.index.max(), freq="7D")
        weekly = weekly.reindex(full_index, fill_value=0)
        weekly.index.name = "Week"
        return weekly.reset_index()

    def insights(self) -> list[str]:
        """Turn the calculated metrics into readable observations."""
        summary = self.summary()
        if summary["total_tasks"] == 0:
            return ["No task data available yet. Add tasks or run --seed to load sample records."]

        messages: list[str] = []
        messages.append(
            f"Completion rate is {summary['completion_rate']}% "
            f"({summary['completed_tasks']} of {summary['total_tasks']} tasks completed)."
        )
        messages.append(
            f"{summary['overdue_tasks']} task(s) are overdue, giving an overdue rate of "
            f"{summary['overdue_rate']}%."
        )
        messages.append(
            f"On-time completion rate is {summary['on_time_rate']}% "
            f"({summary['on_time_completed']} on time, {summary['late_completed']} late)."
        )

        categories = self.category_summary()
        active_categories = categories[categories["Total"] > 0]
        if not active_categories.empty:
            busiest = active_categories.loc[active_categories["Total"].idxmax()]
            messages.append(
                f"{busiest['Category']} is the most active category with "
                f"{int(busiest['Total'])} task(s)."
            )

            rated = active_categories[active_categories["Completed"] > 0]
            if not rated.empty:
                best = rated.loc[rated["Completion Rate %"].idxmax()]
                messages.append(
                    f"{best['Category']} has the highest completion rate at "
                    f"{best['Completion Rate %']}%."
                )

            workload = active_categories.loc[active_categories["Estimated Hours"].idxmax()]
            messages.append(
                f"{workload['Category']} carries the largest estimated workload "
                f"at {workload['Estimated Hours']} hour(s)."
            )

        weekly = self.weekly_trend()
        if not weekly.empty and weekly["Completed"].sum() > 0:
            peak = weekly.loc[weekly["Completed"].idxmax()]
            peak_week = pd.Timestamp(peak["Week"]).strftime("%d %b %Y")
            messages.append(
                f"Weekly completions peaked in the week starting {peak_week} "
                f"with {int(peak['Completed'])} completed task(s)."
            )

        high_priority = self.df[self.df["priority"] == "High"]
        if not high_priority.empty:
            high_completed = int((high_priority["status"] == "Completed").sum())
            high_rate = _percent(high_completed, len(high_priority))
            messages.append(
                f"High-priority tasks have a {high_rate}% completion rate "
                f"({high_completed} of {len(high_priority)})."
            )

        messages.append(
            f"Average turnaround time is {summary['avg_turnaround_days']} day(s), "
            f"with {summary['avg_actual_minutes']} average actual minutes per completed task."
        )
        messages.append(
            f"Overall productivity score: {summary['productivity_score']}/100 "
            "(45% completion, 35% on-time performance, 20% overdue control)."
        )
        return messages
