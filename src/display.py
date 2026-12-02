"""Console table and formatting helpers."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .models import Task


def _text(value: object) -> str:
    return "" if value is None else str(value)


def _shorten(value: object, width: int) -> str:
    text = _text(value)
    if len(text) <= width:
        return text
    if width <= 3:
        return text[:width]
    return text[: width - 3] + "..."


def format_table(
    headers: Sequence[str],
    rows: Iterable[Sequence[object]],
    max_widths: Sequence[int] | None = None,
) -> str:
    """Create a clean plain-text table without external dependencies."""
    row_list = [[_text(cell) for cell in row] for row in rows]
    if not row_list:
        return "No records found."

    column_count = len(headers)
    widths = [len(_text(header)) for header in headers]
    for row in row_list:
        for index in range(column_count):
            value = row[index] if index < len(row) else ""
            widths[index] = max(widths[index], len(value))

    if max_widths:
        for index, limit in enumerate(max_widths[:column_count]):
            widths[index] = min(widths[index], max(1, limit))

    def render_row(values: Sequence[str]) -> str:
        cells = [
            _shorten(values[index] if index < len(values) else "", widths[index]).ljust(widths[index])
            for index in range(column_count)
        ]
        return "| " + " | ".join(cells) + " |"

    separator = "+" + "+".join("-" * (width + 2) for width in widths) + "+"
    lines = [separator, render_row([_text(header) for header in headers]), separator]
    lines.extend(render_row(row) for row in row_list)
    lines.append(separator)
    return "\n".join(lines)


def task_table(tasks: Sequence[Task]) -> str:
    """Render a compact task table for the CLI."""
    if not tasks:
        return "No tasks found."

    rows = []
    for task in tasks:
        actual = "" if task.actual_minutes is None else str(task.actual_minutes)
        rows.append(
            [
                task.task_id,
                task.title,
                task.category,
                task.priority,
                task.status,
                task.due_date,
                task.estimated_minutes,
                actual,
            ]
        )
    return format_table(
        ["ID", "Title", "Category", "Priority", "Status", "Due", "Est", "Actual"],
        rows,
        max_widths=[7, 30, 11, 9, 12, 11, 6, 7],
    )


def summary_table(metrics: dict[str, float | int]) -> str:
    """Format the headline metrics as a two-column table."""
    labels = [
        ("Total tasks", "total_tasks"),
        ("Completed", "completed_tasks"),
        ("Pending", "pending_tasks"),
        ("In progress", "in_progress_tasks"),
        ("Completion rate", "completion_rate"),
        ("Overdue tasks", "overdue_tasks"),
        ("Overdue rate", "overdue_rate"),
        ("On-time rate", "on_time_rate"),
        ("Average turnaround", "avg_turnaround_days"),
        ("Average actual minutes", "avg_actual_minutes"),
        ("Estimated hours", "estimated_hours"),
        ("Actual hours", "actual_hours"),
        ("Productivity score", "productivity_score"),
    ]
    rows = []
    for label, key in labels:
        value = metrics[key]
        if key in {"completion_rate", "overdue_rate", "on_time_rate"}:
            value = f"{value}%"
        elif key == "avg_turnaround_days":
            value = f"{value} days"
        elif key == "avg_actual_minutes":
            value = f"{value} min"
        elif key in {"estimated_hours", "actual_hours"}:
            value = f"{value} h"
        elif key == "productivity_score":
            value = f"{value}/100"
        rows.append([label, value])
    return format_table(["Metric", "Value"], rows)
