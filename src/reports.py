"""Text reports and an HTML dashboard built from analysis results."""

from __future__ import annotations

import base64
import html
from datetime import datetime
from pathlib import Path

import pandas as pd

from .analytics import ProductivityAnalyzer
from .config import (
    APP_NAME,
    REPORTS_DIR,
    STUDENT_COURSE,
    STUDENT_NAME,
    STUDENT_ROLL,
    STUDENT_SECTION,
)
from .display import format_table, summary_table


def _category_rows(frame: pd.DataFrame) -> list[list[object]]:
    return [
        [
            row["Category"],
            row["Total"],
            row["Completed"],
            f"{row['Completion Rate %']}%",
            f"{row['On-time %']}%",
            row["Overdue"],
            f"{row['Estimated Hours']} h",
            f"{row['Actual Hours']} h",
        ]
        for _, row in frame.iterrows()
    ]


def _priority_rows(frame: pd.DataFrame) -> list[list[object]]:
    return [
        [
            row["Priority"],
            row["Total"],
            row["Pending"],
            row["In Progress"],
            row["Completed"],
            f"{row['Completion Rate %']}%",
        ]
        for _, row in frame.iterrows()
    ]


def _weekly_rows(frame: pd.DataFrame) -> list[list[object]]:
    return [
        [
            pd.Timestamp(row["Week"]).strftime("%d %b %Y"),
            row["Created"],
            row["Completed"],
        ]
        for _, row in frame.iterrows()
    ]


def build_summary_text(
    analyzer: ProductivityAnalyzer,
    chart_paths: dict[str, Path],
) -> str:
    """Create the main plain-text analysis report."""
    metrics = analyzer.summary()
    categories = analyzer.category_summary()
    priorities = analyzer.priority_summary()
    weekly = analyzer.weekly_trend()

    parts = [
        "=" * 78,
        APP_NAME.upper(),
        "=" * 78,
        f"Student      : {STUDENT_NAME}",
        f"Roll number  : {STUDENT_ROLL}",
        f"Course       : {STUDENT_COURSE}",
        f"Section      : {STUDENT_SECTION}",
        f"Generated at : {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
        "",
        "1. OVERALL PRODUCTIVITY METRICS",
        "-" * 78,
        summary_table(metrics),
        "",
        "2. CATEGORY SUMMARY",
        "-" * 78,
        format_table(
            [
                "Category",
                "Total",
                "Completed",
                "Completion %",
                "On-time %",
                "Overdue",
                "Estimated",
                "Actual",
            ],
            _category_rows(categories),
            max_widths=[12, 7, 10, 12, 10, 9, 11, 10],
        ),
        "",
        "3. PRIORITY SUMMARY",
        "-" * 78,
        format_table(
            ["Priority", "Total", "Pending", "In Progress", "Completed", "Completion %"],
            _priority_rows(priorities),
            max_widths=[10, 7, 9, 12, 11, 12],
        ),
        "",
        "4. WEEKLY CREATION AND COMPLETION TREND",
        "-" * 78,
        format_table(["Week starting", "Created", "Completed"], _weekly_rows(weekly)),
        "",
        "5. INSIGHTS",
        "-" * 78,
    ]
    parts.extend(f"- {message}" for message in analyzer.insights())
    parts.extend(
        [
            "",
            "6. GENERATED CHARTS",
            "-" * 78,
        ]
    )
    parts.extend(f"- {title}: {path.name}" for title, path in chart_paths.items())
    parts.append("")
    return "\n".join(parts)


def _image_data_uri(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def build_dashboard_html(
    analyzer: ProductivityAnalyzer,
    chart_paths: dict[str, Path],
) -> str:
    """Create a self-contained HTML dashboard with embedded charts."""
    metrics = analyzer.summary()
    categories = analyzer.category_summary()
    priorities = analyzer.priority_summary()
    weekly = analyzer.weekly_trend().copy()
    if not weekly.empty:
        weekly["Week"] = weekly["Week"].dt.strftime("%d %b %Y")

    cards = [
        ("Total tasks", metrics["total_tasks"]),
        ("Completed", metrics["completed_tasks"]),
        ("Completion rate", f"{metrics['completion_rate']}%"),
        ("On-time rate", f"{metrics['on_time_rate']}%"),
        ("Overdue", metrics["overdue_tasks"]),
        ("Productivity score", f"{metrics['productivity_score']}/100"),
    ]
    cards_html = "".join(
        f'<div class="card"><span>{html.escape(label)}</span><strong>{html.escape(str(value))}</strong></div>'
        for label, value in cards
    )

    insights_html = "".join(
        f"<li>{html.escape(message)}</li>" for message in analyzer.insights()
    )

    charts_html = "".join(
        f"""
        <figure>
          <img src="{_image_data_uri(path)}" alt="{html.escape(title)}">
          <figcaption>{html.escape(title)}</figcaption>
        </figure>
        """
        for title, path in chart_paths.items()
    )

    category_html = categories.to_html(
        index=False,
        classes="data-table",
        border=0,
        escape=True,
        justify="left",
    )
    priority_html = priorities.to_html(
        index=False,
        classes="data-table",
        border=0,
        escape=True,
        justify="left",
    )
    weekly_html = (
        weekly.to_html(
            index=False,
            classes="data-table",
            border=0,
            escape=True,
            justify="left",
        )
        if not weekly.empty
        else "<p>No weekly data available.</p>"
    )

    generated = datetime.now().strftime("%d %b %Y, %I:%M %p")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(APP_NAME)} Dashboard</title>
  <style>
    :root {{
      --ink: #16202a;
      --muted: #5c6b7a;
      --line: #dce3ea;
      --blue: #245b8f;
      --green: #2e7d4f;
      --paper: #ffffff;
      --wash: #f4f7fa;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", Arial, sans-serif;
      background: var(--wash);
      color: var(--ink);
      line-height: 1.5;
    }}
    .page {{ max-width: 1180px; margin: 0 auto; padding: 32px 26px 54px; }}
    header {{
      background: linear-gradient(135deg, #123b5d, #245b8f 55%, #2e7d4f);
      color: white;
      border-radius: 18px;
      padding: 30px 34px;
      box-shadow: 0 12px 28px rgba(18, 59, 93, .18);
    }}
    header h1 {{ margin: 0 0 8px; font-size: 30px; }}
    header p {{ margin: 3px 0; color: #e6f0f7; }}
    .meta {{ margin-top: 16px; display: flex; flex-wrap: wrap; gap: 10px 24px; font-size: 14px; }}
    .meta span {{ background: rgba(255,255,255,.13); padding: 7px 11px; border-radius: 999px; }}
    .cards {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; margin: 22px 0; }}
    .card {{
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 12px;
      padding: 15px 16px;
      box-shadow: 0 5px 14px rgba(22, 32, 42, .05);
    }}
    .card span {{ display: block; color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .05em; }}
    .card strong {{ display: block; margin-top: 4px; font-size: 23px; color: var(--blue); }}
    section {{
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 22px 24px;
      margin: 18px 0;
      box-shadow: 0 5px 14px rgba(22, 32, 42, .04);
    }}
    h2 {{ margin: 0 0 14px; font-size: 20px; color: var(--blue); }}
    .insights {{ margin: 0; padding-left: 22px; }}
    .insights li {{ margin: 7px 0; }}
    .chart-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
    figure {{ margin: 0; border: 1px solid var(--line); border-radius: 10px; padding: 10px; background: #fbfcfd; }}
    figure img {{ width: 100%; height: auto; display: block; }}
    figcaption {{ text-align: center; color: var(--muted); font-size: 13px; margin-top: 8px; }}
    .data-table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    .data-table th, .data-table td {{ border-bottom: 1px solid var(--line); padding: 8px 9px; text-align: left; }}
    .data-table th {{ background: #eef3f7; color: #24445f; }}
    .data-table tr:nth-child(even) td {{ background: #fafbfd; }}
    footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 26px; }}
    @media (max-width: 900px) {{
      .cards {{ grid-template-columns: repeat(2, 1fr); }}
      .chart-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="page">
    <header>
      <h1>{html.escape(APP_NAME)}</h1>
      <p>Task management, productivity analysis and visual insights.</p>
      <div class="meta">
        <span>{html.escape(STUDENT_NAME)}</span>
        <span>Roll No. {html.escape(STUDENT_ROLL)}</span>
        <span>{html.escape(STUDENT_COURSE)} — Section {html.escape(STUDENT_SECTION)}</span>
        <span>Generated {html.escape(generated)}</span>
      </div>
    </header>

    <div class="cards">{cards_html}</div>

    <section>
      <h2>Productivity Insights</h2>
      <ul class="insights">{insights_html}</ul>
    </section>

    <section>
      <h2>Visual Insights</h2>
      <div class="chart-grid">{charts_html}</div>
    </section>

    <section>
      <h2>Category Summary</h2>
      {category_html}
    </section>

    <section>
      <h2>Priority Summary</h2>
      {priority_html}
    </section>

    <section>
      <h2>Weekly Trend</h2>
      {weekly_html}
    </section>

    <footer>
      Generated by {html.escape(APP_NAME)} · Local CSV data · Pandas + Matplotlib
    </footer>
  </div>
</body>
</html>
"""


def write_reports(
    analyzer: ProductivityAnalyzer,
    chart_paths: dict[str, Path],
    output_dir: Path = REPORTS_DIR,
) -> dict[str, Path]:
    """Write summary.txt, insights.txt and dashboard.html."""
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = output_dir / "summary.txt"
    insights_path = output_dir / "insights.txt"
    dashboard_path = output_dir / "dashboard.html"

    summary_path.write_text(build_summary_text(analyzer, chart_paths), encoding="utf-8")
    insights_path.write_text(
        "\n".join(f"- {message}" for message in analyzer.insights()) + "\n",
        encoding="utf-8",
    )
    dashboard_path.write_text(
        build_dashboard_html(analyzer, chart_paths),
        encoding="utf-8",
    )

    return {
        "summary": summary_path,
        "insights": insights_path,
        "dashboard": dashboard_path,
    }
