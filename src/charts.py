"""Matplotlib chart generation for productivity insights."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
from matplotlib.ticker import FuncFormatter

from .analytics import ProductivityAnalyzer
from .config import CHARTS_DIR

COLORS = {
    "blue": "#4C78A8",
    "orange": "#F58518",
    "green": "#54A24B",
    "red": "#E45756",
    "teal": "#72B7B2",
    "grey": "#7F7F7F",
}

plt.rcParams.update(
    {
        "font.size": 10,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#CCCCCC",
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "--",
    }
)


def _finish(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def _empty_chart(path: Path, title: str, message: str = "No data available yet.") -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.text(
        0.5,
        0.55,
        message,
        ha="center",
        va="center",
        fontsize=13,
        color=COLORS["grey"],
        transform=ax.transAxes,
    )
    ax.set_title(title)
    ax.axis("off")
    return _finish(fig, path)


def _weekly_completion_chart(analyzer: ProductivityAnalyzer, path: Path) -> Path:
    weekly = analyzer.weekly_trend()
    if weekly.empty:
        return _empty_chart(path, "Weekly Task Creation and Completion Trend")

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    ax.plot(
        weekly["Week"],
        weekly["Created"],
        color=COLORS["blue"],
        marker="o",
        linewidth=2.2,
        markersize=5,
        label="Created",
    )
    ax.plot(
        weekly["Week"],
        weekly["Completed"],
        color=COLORS["green"],
        marker="s",
        linewidth=2.2,
        markersize=5,
        label="Completed",
    )
    ax.set_title("Weekly Task Creation and Completion Trend")
    ax.set_xlabel("Week starting")
    ax.set_ylabel("Number of tasks")
    ax.legend(loc="upper left", frameon=True)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    fig.autofmt_xdate(rotation=35, ha="right")
    return _finish(fig, path)


def _category_distribution_chart(analyzer: ProductivityAnalyzer, path: Path) -> Path:
    summary = analyzer.category_summary()
    active = summary[summary["Total"] > 0]
    if active.empty:
        return _empty_chart(path, "Task Distribution by Category")

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    bars = ax.bar(active["Category"], active["Total"], color=COLORS["blue"], width=0.62)
    ax.set_title("Task Distribution by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Number of tasks")
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.bar_label(bars, padding=3, fontsize=10)
    ax.set_ylim(0, max(1, int(active["Total"].max()) + 2))
    return _finish(fig, path)


def _priority_status_chart(analyzer: ProductivityAnalyzer, path: Path) -> Path:
    summary = analyzer.priority_summary()
    active = summary[summary["Total"] > 0]
    if active.empty:
        return _empty_chart(path, "Task Status by Priority")

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    x = range(len(active))
    pending = active["Pending"].to_numpy()
    in_progress = active["In Progress"].to_numpy()
    completed = active["Completed"].to_numpy()

    ax.bar(x, pending, width=0.6, label="Pending", color=COLORS["orange"])
    ax.bar(x, in_progress, width=0.6, bottom=pending, label="In Progress", color=COLORS["teal"])
    ax.bar(
        x,
        completed,
        width=0.6,
        bottom=pending + in_progress,
        label="Completed",
        color=COLORS["green"],
    )
    ax.set_xticks(list(x), active["Priority"].tolist())
    ax.set_title("Task Status by Priority")
    ax.set_xlabel("Priority")
    ax.set_ylabel("Number of tasks")
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.legend(loc="upper right", frameon=True)
    return _finish(fig, path)


def _completion_rate_chart(analyzer: ProductivityAnalyzer, path: Path) -> Path:
    summary = analyzer.category_summary()
    active = summary[summary["Total"] > 0]
    if active.empty:
        return _empty_chart(path, "Completion Rate by Category")

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    bars = ax.bar(
        active["Category"],
        active["Completion Rate %"],
        color=COLORS["green"],
        width=0.62,
    )
    ax.set_title("Completion Rate by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Completion rate")
    ax.set_ylim(0, 105)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0f}%"))
    ax.bar_label(bars, labels=[f"{value:.0f}%" for value in active["Completion Rate %"]], padding=3)
    return _finish(fig, path)


def _workload_chart(analyzer: ProductivityAnalyzer, path: Path) -> Path:
    summary = analyzer.category_summary()
    active = summary[summary["Total"] > 0].copy()
    if active.empty:
        return _empty_chart(path, "Estimated vs Actual Workload by Category")

    active = active.sort_values("Estimated Hours", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 5.4))
    y = range(len(active))
    height = 0.36
    estimated = active["Estimated Hours"].to_numpy()
    actual = active["Actual Hours"].to_numpy()
    ax.barh([value + height / 2 for value in y], estimated, height=height, label="Estimated", color=COLORS["blue"])
    ax.barh([value - height / 2 for value in y], actual, height=height, label="Actual (completed)", color=COLORS["orange"])
    ax.set_yticks(list(y), active["Category"].tolist())
    ax.set_title("Estimated vs Actual Workload by Category")
    ax.set_xlabel("Hours")
    ax.set_ylabel("Category")
    ax.legend(loc="lower right", frameon=True)
    ax.bar_label(ax.containers[0], fmt="%.1f h", padding=3, fontsize=8)
    ax.bar_label(ax.containers[1], fmt="%.1f h", padding=3, fontsize=8)
    return _finish(fig, path)


def generate_all_charts(
    analyzer: ProductivityAnalyzer,
    output_dir: Path = CHARTS_DIR,
) -> dict[str, Path]:
    """Generate every chart and return a title-to-path mapping."""
    output_dir.mkdir(parents=True, exist_ok=True)
    charts = {
        "Weekly Completion Trend": _weekly_completion_chart(
            analyzer, output_dir / "completion_trend.png"
        ),
        "Category Distribution": _category_distribution_chart(
            analyzer, output_dir / "category_distribution.png"
        ),
        "Status by Priority": _priority_status_chart(
            analyzer, output_dir / "priority_status.png"
        ),
        "Completion Rate by Category": _completion_rate_chart(
            analyzer, output_dir / "completion_rate_by_category.png"
        ),
        "Workload by Category": _workload_chart(
            analyzer, output_dir / "workload_by_category.png"
        ),
    }
    return charts
