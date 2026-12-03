"""Build a concise 19-page KaryaDrishti capstone report.

Content is plain and grayscale; only the five Matplotlib charts keep their
colour. Screenshots are converted to grayscale to match the written content.
"""

from __future__ import annotations

import html
import shutil
import subprocess
import tempfile
from pathlib import Path

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "report_assets_condensed"
SCREENSHOTS = DOCS / "screenshots"
CHARTS = ROOT / "charts"
OUT_DIR = Path(r"C:\Users\somen\OneDrive\Desktop\python.capstone")
OUT_PDF = OUT_DIR / "Somendra_Mishra_2601060088_KaryaDrishti_Report.pdf"
REPORT_HTML = DOCS / "condensed_report.html"

STUDENT = "Somendra Mishra"
ROLL = "2601060088"
COURSE = "BCA (AI &amp; DS)"
SECTION = "C"
REPORT_DATE = "03 December 2026"
REPO = "https://github.com/Somendra-Mishra/python-productivity-capstone"

CSS = r"""
@page { size: A4; margin: 18mm 17mm 16mm 17mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
  margin: 0;
  color: #1a1a1a;
  font-family: "Segoe UI", "Calibri", Arial, sans-serif;
  font-size: 10.2pt;
  line-height: 1.5;
}
p { margin: 0 0 6pt; text-align: justify; }
h1, h2, h3 {
  font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
  color: #1a1a1a;
}
h1.chapter {
  font-size: 20pt;
  margin: 0 0 4mm;
  padding-bottom: 2.4mm;
  border-bottom: 1.8pt solid #444444;
  page-break-before: always;
}
h1.chapter .num { color: #555555; margin-right: 3mm; }
h1.front-title {
  font-size: 22pt;
  margin: 0 0 5mm;
  padding-bottom: 2.4mm;
  border-bottom: 1.8pt solid #444444;
}
h2 { font-size: 12.8pt; margin: 5.5mm 0 2.2mm; page-break-after: avoid; }
h3 { font-size: 11pt; margin: 4mm 0 1.6mm; color: #333333; page-break-after: avoid; }
ul, ol { margin: 0 0 6pt 3mm; padding-left: 4.5mm; }
li { margin-bottom: 1.8pt; }
strong { color: #111111; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 2mm 0 4mm;
  font-size: 8.5pt;
  page-break-inside: avoid;
}
thead { display: table-header-group; }
th { background: #ececec; color: #1a1a1a; text-align: left; font-weight: 600; }
th, td { border: 0.6pt solid #cccccc; padding: 1.8mm 2mm; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f7f7f7; }
caption { caption-side: top; text-align: left; font-size: 8.7pt; color: #555555; padding-bottom: 1.5mm; }
.tbl-label { color: #1a1a1a; font-weight: 700; }
figure { margin: 2.5mm 0 4mm; page-break-inside: avoid; text-align: center; }
figure img { max-width: 100%; border: 0.6pt solid #d0d0d0; }
figcaption { font-size: 8.6pt; color: #555555; margin-top: 1.5mm; text-align: center; }
.fig-label { color: #1a1a1a; font-weight: 700; }
.code {
  background: #1b1b1b;
  color: #ededed;
  border-radius: 1.4mm;
  padding: 2.6mm 3.6mm;
  font-family: Consolas, "Courier New", monospace;
  font-size: 8pt;
  line-height: 1.42;
  white-space: pre-wrap;
  page-break-inside: avoid;
  margin: 2mm 0 4mm;
}
.note {
  background: #f2f2f2;
  border-left: 3pt solid #444444;
  padding: 2.6mm 3.6mm;
  margin: 2.5mm 0 4mm;
  font-size: 9.2pt;
  page-break-inside: avoid;
}
.kpi-grid { display: flex; gap: 2.4mm; margin: 2.5mm 0 4mm; }
.kpi {
  flex: 1;
  border: 0.6pt solid #d0d0d0;
  border-top: 2.2pt solid #444444;
  background: #fbfbfb;
  padding: 2.2mm 2.6mm;
}
.kpi .label { font-size: 7pt; letter-spacing: 0.05em; text-transform: uppercase; color: #777777; }
.kpi .value { font-size: 14pt; font-weight: 700; color: #111111; line-height: 1.2; }
.kpi .sub { font-size: 7.4pt; color: #777777; }
.anchor { font-size: 1px; color: #ffffff; line-height: 0; letter-spacing: 0; }
.front { page-break-after: always; }
.keep { page-break-inside: avoid; }
.small { font-size: 8.4pt; color: #666666; }
.center { text-align: center; }
.cover-simple {
  height: 255mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 10mm 4mm;
  page-break-after: always;
}
.cs-top { text-align: center; }
.cs-kicker { font-size: 9pt; letter-spacing: 0.18em; text-transform: uppercase; color: #555555; font-weight: 700; }
.cs-rule { width: 40mm; height: 1.2pt; background: #444444; margin: 4mm auto 0; }
.cs-middle { text-align: center; margin-top: 4mm; }
.cs-middle h1 { font-size: 30pt; line-height: 1.14; margin: 0 0 5mm; border: 0; color: #111111; }
.cs-sub { font-size: 11.8pt; line-height: 1.5; color: #444444; max-width: 132mm; margin: 0 auto; }
.cs-details { width: 124mm; margin: 0 auto; }
.cs-details table { width: 100%; margin: 0; font-size: 10.4pt; }
.cs-details td { border: 0; padding: 1.7mm 0; vertical-align: top; }
.cs-details tbody tr:nth-child(even) td { background: transparent; }
.cs-details td:first-child { width: 38mm; color: #666666; }
.cs-bottom {
  text-align: center;
  font-size: 9.4pt;
  color: #555555;
  border-top: 0.8pt solid #bbbbbb;
  padding-top: 4mm;
}
.toc-row { display: flex; align-items: baseline; gap: 2mm; margin-bottom: 0.6mm; }
.toc-l1 { font-size: 9.6pt; font-weight: 600; color: #1a1a1a; margin-top: 1.4mm; }
.toc-l2 { font-size: 8.8pt; color: #444444; margin-left: 7mm; }
.toc-title { max-width: 150mm; }
.toc-dots { flex: 1; border-bottom: 0.7pt dotted #bbbbbb; margin: 0 2mm 1.3mm; }
.toc-page { width: 12mm; text-align: right; font-variant-numeric: tabular-nums; }
.arch { margin: 2.5mm 0 4mm; page-break-inside: avoid; }
.arch-layer {
  border: 0.8pt solid #cccccc;
  border-left: 3.6pt solid #444444;
  background: #f8f8f8;
  padding: 2.4mm 3.6mm;
  border-radius: 1.2mm;
}
.arch-layer.alt { background: #f3f3f3; }
.arch-layer.data { background: #eeeeee; }
.arch-name { font-weight: 700; color: #1a1a1a; font-size: 9.6pt; }
.arch-files { font-family: Consolas, "Courier New", monospace; font-size: 7.8pt; color: #666666; margin-top: 0.6mm; }
.arch-arrow { text-align: center; color: #444444; font-size: 9pt; margin: 0.8mm 0; }
"""

TOC = [
    (0, "Abstract", "ANCHABS"),
    (0, "1. Introduction", "ANCHCH1"),
    (1, "1.1 Background and Problem", "ANCHS11"),
    (1, "1.2 Objectives", "ANCHS12"),
    (1, "1.3 Scope", "ANCHS13"),
    (1, "1.4 Methodology", "ANCHS14"),
    (1, "1.5 Organisation of the Report", "ANCHS15"),
    (1, "1.6 Expected Outcomes", "ANCHS16"),
    (0, "2. Requirement Analysis", "ANCHCH2"),
    (1, "2.1 Existing Systems", "ANCHS21"),
    (1, "2.2 Functional Requirements", "ANCHS22"),
    (1, "2.3 Non-Functional Requirements", "ANCHS23"),
    (1, "2.4 Platform Requirements", "ANCHS24"),
    (0, "3. System Design", "ANCHCH3"),
    (1, "3.1 Architecture", "ANCHS31"),
    (1, "3.2 Modules", "ANCHS32"),
    (1, "3.3 Data Model", "ANCHS33"),
    (1, "3.4 Priority and Storage", "ANCHS34"),
    (0, "4. Implementation", "ANCHCH4"),
    (1, "4.1 Technology and Structure", "ANCHS41"),
    (1, "4.2 Task Management Screens", "ANCHS42"),
    (1, "4.3 Validation Screens", "ANCHS43"),
    (1, "4.4 Analysis and Charts", "ANCHS44"),
    (0, "5. Results and Discussion", "ANCHCH5"),
    (1, "5.1 Overall Metrics", "ANCHS51"),
    (1, "5.2 Visual Analysis", "ANCHS52"),
    (1, "5.3 Summary Tables", "ANCHS53"),
    (1, "5.4 Discussion", "ANCHS54"),
    (0, "6. Testing and Validation", "ANCHCH6"),
    (1, "6.1 Test Strategy", "ANCHS61"),
    (1, "6.2 Results and Cases", "ANCHS62"),
    (1, "6.3 Reproducibility", "ANCHS63"),
    (0, "7. Conclusion and Future Scope", "ANCHCH7"),
    (1, "7.1 Summary of Work", "ANCHS71"),
    (1, "7.2 Future Scope", "ANCHS72"),
    (1, "7.3 Key Achievements", "ANCHS73"),
    (0, "References", "ANCHREF"),
    (0, "Appendix: Evidence Index", "ANCHAPP"),
]

FIGURES = [
    ("ANCHF31", "3.1", "Layered architecture of KaryaDrishti"),
    ("ANCHF41", "4.1", "Main menu"),
    ("ANCHF42", "4.2", "Task list with sample records"),
    ("ANCHF43", "4.3", "Adding a task with automatic priority"),
    ("ANCHF44", "4.4", "Validation and exception handling"),
    ("ANCHF45", "4.5", "Weekly task creation and completion trend"),
    ("ANCHF46", "4.6", "Task distribution by category"),
    ("ANCHF47", "4.7", "Task status by priority"),
    ("ANCHF48", "4.8", "Completion rate by category"),
    ("ANCHF49", "4.9", "Estimated versus actual workload"),
    ("ANCHF61", "6.1", "Automated test results"),
]

TABLES = [
    ("ANCHT21", "2.1", "Limitations of common task-tracking approaches"),
    ("ANCHT22", "2.2", "Functional requirements"),
    ("ANCHT23", "2.3", "Non-functional requirements"),
    ("ANCHT24", "2.4", "Platform requirements"),
    ("ANCHT31", "3.1", "Module responsibilities"),
    ("ANCHT32", "3.2", "Task data dictionary"),
    ("ANCHT41", "4.1", "Technology stack"),
    ("ANCHT51", "5.1", "Overall productivity metrics"),
    ("ANCHT52", "5.2", "Category summary"),
    ("ANCHT53", "5.3", "Priority summary"),
    ("ANCHT61", "6.1", "Test coverage by module"),
    ("ANCHT62", "6.2", "Selected test cases"),
    ("ANCHT71", "7.1", "Future enhancements"),
    ("ANCHTA1", "A.1", "Evidence and deliverable index"),
]


def _resize(src: Path, dest: Path, width: int = 1100, grayscale: bool = False) -> None:
    image = Image.open(src).convert("RGB")
    if grayscale:
        image = image.convert("L").convert("RGB")
    if image.width > width:
        height = round(image.height * width / image.width)
        image = image.resize((width, height), Image.LANCZOS)
    image.save(dest, "PNG", optimize=True)


def prepare_assets() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    _resize(SCREENSHOTS / "01_main_menu.png", ASSETS / "menu.png", grayscale=True)
    _resize(SCREENSHOTS / "02_task_table.png", ASSETS / "task_table.png", grayscale=True)
    _resize(SCREENSHOTS / "03_add_task.png", ASSETS / "add_task.png", grayscale=True)
    _resize(SCREENSHOTS / "05_validation_demo.png", ASSETS / "validation.png", grayscale=True)
    _resize(SCREENSHOTS / "06_test_results.png", ASSETS / "tests.png", grayscale=True)
    for chart in sorted(CHARTS.glob("*.png")):
        _resize(chart, ASSETS / f"chart_{chart.stem}.png", width=1200)


def an(key: str) -> str:
    return f'<span class="anchor">{key}</span>'


def figure(key: str, number: str, caption: str, asset: str, width: str = "100%") -> str:
    src = (ASSETS / asset).as_uri()
    return (
        f'<figure>{an(key)}<img src="{src}" style="width:{width};">'
        f'<figcaption><span class="fig-label">Figure {number}:</span> {caption}</figcaption></figure>'
    )


def table(key, number, caption, headers, rows, widths=None) -> str:
    head = "".join(
        f'<th' + (f' style="width:{widths[i]}"' if widths else "") + f'>{cell}</th>'
        for i, cell in enumerate(headers)
    )
    body = "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows
    )
    return (
        f'<div>{an(key)}<table><caption><span class="tbl-label">Table {number}:</span> {caption}</caption>'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def code(text: str) -> str:
    return f'<div class="code">{html.escape(text.strip())}</div>'


def toc_rows(pages: dict[str, str]) -> str:
    rows = []
    for level, title, key in TOC:
        label = pages.get(key, "00")
        cls = "toc-l1" if level == 0 else "toc-l2"
        rows.append(
            f'<div class="toc-row {cls}"><span class="toc-title">{title}</span>'
            f'<span class="toc-dots"></span><span class="toc-page">{label}</span></div>'
        )
    return "\n".join(rows)


def build_html(pages: dict[str, str]) -> str:
    H: list[str] = []
    H.append(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>KaryaDrishti — Capstone Report</title>
<style>{CSS}</style></head><body>""")

    # Cover
    H.append(f"""
<div class="cover-simple">
  <div class="cs-top">
    <div class="cs-kicker">Capstone Project Report</div>
    <div class="cs-rule"></div>
  </div>
  <div class="cs-middle">
    <h1>KaryaDrishti</h1>
    <div class="cs-sub">A Python task management and productivity analysis application</div>
  </div>
  <div class="cs-details">
    <table>
      <tr><td>Submitted by</td><td><strong>{STUDENT}</strong></td></tr>
      <tr><td>Roll Number</td><td>{ROLL}</td></tr>
      <tr><td>Course</td><td>Bachelor of Computer Applications (Artificial Intelligence and Data Science)</td></tr>
      <tr><td>Section</td><td>{SECTION}</td></tr>
      <tr><td>Academic Year</td><td>2026&ndash;27</td></tr>
      <tr><td>Department</td><td>Computer Applications</td></tr>
      <tr><td>Repository</td><td>github.com/Somendra-Mishra/python-productivity-capstone</td></tr>
    </table>
  </div>
  <div class="cs-bottom">Submitted in partial fulfilment of the requirements for the award of the degree of Bachelor of Computer Applications</div>
</div>""")

    # TOC
    H.append(f"""
<section class="front">
  {an("ANCHTOC")}
  <h1 class="front-title">Table of Contents</h1>
  {toc_rows(pages)}
</section>""")

    # Abstract
    H.append(f"""
<section class="front">
  {an("ANCHABS")}
  <h1 class="front-title">Abstract</h1>
  <p class="lead"><strong>KaryaDrishti</strong> turns simple task records into measurable productivity insight.</p>
  <p>KaryaDrishti is a menu-driven Python application for recording tasks, tracking completion and understanding productivity patterns. It was built as a capstone project to demonstrate the full lifecycle of a data application: requirements, design, implementation, analysis, testing and documentation.</p>
  <p>Tasks are stored in a UTF-8 CSV file and managed through add, view, search, update, complete and delete operations. The system validates dates, categories, priorities, statuses and effort values, and it handles malformed rows and missing files without crashing. Pandas cleans the data, derives completion and overdue flags, and calculates completion rate, on-time rate, average turnaround, workload and a weighted productivity score. Matplotlib produces five labelled charts and a self-contained HTML dashboard combines the metrics, insights, charts and summary tables.</p>
  <table>
    <caption><span class="tbl-label">Project at a glance</span></caption>
    <tbody>
      <tr><td><strong>Project</strong></td><td>KaryaDrishti — task management and productivity analysis</td></tr>
      <tr><td><strong>Student</strong></td><td>{STUDENT} · Roll {ROLL} · {COURSE}, Section {SECTION}</td></tr>
      <tr><td><strong>Stack</strong></td><td>Python 3.14, CSV, Pandas, Matplotlib, unittest</td></tr>
      <tr><td><strong>Dataset</strong></td><td>40 tasks, 6 categories, 9 weeks</td></tr>
      <tr><td><strong>Result</strong></td><td>80.0% completion · 93.8% on-time · score 84.8/100</td></tr>
      <tr><td><strong>Verification</strong></td><td>39 automated tests passing</td></tr>
    </tbody>
  </table>
  <div class="note"><strong>Keywords:</strong> Python, CSV, Pandas, Matplotlib, task management, productivity analytics, data visualisation, unit testing.</div>
</section>""")

    # Chapter 1
    H.append(f"""
<h1 class="chapter">{an("ANCHCH1")}<span class="num">1.</span>Introduction</h1>

<h2>{an("ANCHS11")}1.1 Background and Problem</h2>
<p>Personal productivity is the result of small decisions: what to work on, when to start and how much time to reserve. When these decisions are made from memory, important work is easily displaced by urgent but less valuable activity. A task list externalises those decisions; a task list that also records dates, effort and outcomes creates a dataset that can be analysed.</p>
<p>Most simple task lists stop at storage. They show what is pending but do not explain why work is late, which categories consume the most effort, or whether completion is improving. Tasks are also scattered across notebooks, chat messages and spreadsheets, which causes duplication, no single view of deadlines and no evidence for planning.</p>
<p>The problem addressed by this project is to provide <strong>one integrated application</strong> that records tasks consistently, stores them in an open format, applies clear priority rules and converts the records into useful productivity metrics and visuals.</p>

<h2>{an("ANCHS12")}1.2 Objectives</h2>
<ol>
  <li>Build one menu-driven Python application for task management.</li>
  <li>Provide complete create, read, update, complete and delete operations.</li>
  <li>Persist records in a readable CSV file with backup and safe writes.</li>
  <li>Apply consistent category and priority rules, including manual overrides.</li>
  <li>Validate input and handle expected errors without crashing.</li>
  <li>Analyse productivity with Pandas and generate written insights.</li>
  <li>Produce labelled Matplotlib charts and a self-contained HTML dashboard.</li>
  <li>Verify the application with automated tests and document the evidence.</li>
</ol>

<h2>{an("ANCHS13")}1.3 Scope</h2>
<p>The project is deliberately a single-user, local-first desktop application. It covers the full data lifecycle from entry to insight while staying easy to run, inspect and evaluate.</p>
<table>
<caption><span class="tbl-label">Scope:</span> included and excluded functionality</caption>
<thead><tr><th style="width:50%">Included</th><th>Excluded</th></tr></thead>
<tbody>
<tr><td>Task CRUD, search and filters</td><td>Multi-user accounts and authentication</td></tr>
<tr><td>CSV persistence with backup</td><td>Cloud synchronisation and mobile apps</td></tr>
<tr><td>Automatic and manual priority</td><td>Real-time collaboration</td></tr>
<tr><td>Completion and effort tracking</td><td>Calendar, email or messaging integration</td></tr>
<tr><td>Pandas metrics and insights</td><td>Predictive machine-learning models</td></tr>
<tr><td>Matplotlib charts and HTML dashboard</td><td>Interactive web application</td></tr>
</tbody></table>

<h2>{an("ANCHS14")}1.4 Methodology</h2>
<p>The project followed the five capstone phases. Each phase produced a deliverable that fed the next phase.</p>
<table>
<caption><span class="tbl-label">Table 1.1:</span> Phase-wise methodology</caption>
<thead><tr><th style="width:18%">Phase</th><th>Main activities</th><th style="width:28%">Deliverable</th></tr></thead>
<tbody>
<tr><td><strong>1. Design</strong></td><td>Problem, users, data fields, rules, storage and module boundaries.</td><td>Design document and data dictionary.</td></tr>
<tr><td><strong>2. Implementation</strong></td><td>Task model, CSV storage, CRUD, validation and console interface.</td><td>Working application with sample data.</td></tr>
<tr><td><strong>3. Analysis</strong></td><td>Clean data with Pandas, calculate metrics and generate charts.</td><td>Metrics, five charts and dashboard.</td></tr>
<tr><td><strong>4. Testing</strong></td><td>Unit tests, boundaries and invalid-input evidence.</td><td>39 passing tests and traces.</td></tr>
<tr><td><strong>5. Documentation</strong></td><td>README, screenshots, report and public repository.</td><td>Submission package.</td></tr>
</tbody></table>

<h2>{an("ANCHS15")}1.5 Organisation of the Report</h2>
<p><strong>Chapter 2</strong> analyses requirements and feasibility. <strong>Chapter 3</strong> presents the architecture, modules and data model. <strong>Chapter 4</strong> describes the implementation with screenshots. <strong>Chapter 5</strong> reports the metrics, charts and discussion. <strong>Chapter 6</strong> documents testing and evidence. <strong>Chapter 7</strong> concludes the work and outlines future scope. References and an evidence index close the report.</p>

<h2>{an("ANCHS16")}1.6 Expected Outcomes</h2>
<ul>
  <li>A single application that replaces scattered notes with one consistent task record.</li>
  <li>Clear, testable rules for categories, priority, status and effort.</li>
  <li>Reproducible productivity metrics, five charts and a self-contained dashboard.</li>
  <li>Evidence of correctness through automated tests and captured demonstrations.</li>
</ul>""")

    # Chapter 2
    H.append(f"""
<h1 class="chapter">{an("ANCHCH2")}<span class="num">2.</span>Requirement Analysis</h1>

<h2>{an("ANCHS21")}2.1 Existing Systems and Their Limitations</h2>
<p>Several approaches to task tracking are in common use. Each has strengths, but none gives the combination of simple local storage, consistent rules and custom analysis required here.</p>
{table("ANCHT21", "2.1", "Limitations of common task-tracking approaches", ["Approach", "Strengths", "Limitations"], [
    ["Paper notebook", "Fast, portable, no power needed", "No search, reminders, backup or analysis"],
    ["Spreadsheet", "Flexible columns and formulas", "Manual formulas, weak validation, easy to corrupt"],
    ["Notes app", "Convenient capture and syncing", "Deadlines and completion tracking are informal"],
    ["Task app", "Rich reminders and mobile access", "Closed format, limited custom analysis"],
    ["Ad-hoc scripts", "Fully customisable", "Fragile, undocumented and hard to reproduce"],
], widths=["20%", "34%", "46%"])}
<p>The common gap is a small, transparent system that treats the task list as a dataset. KaryaDrishti fills that gap without replacing a full commercial task manager.</p>

<h2>{an("ANCHS22")}2.2 Functional Requirements</h2>
{table("ANCHT22", "2.2", "Functional requirements", ["ID", "Requirement", "Acceptance condition"], [
    ["FR-01", "Add a task", "A valid task is saved with a unique ID and listed"],
    ["FR-02", "Generate IDs", "IDs follow T0001, T0002, ..."],
    ["FR-03", "Validate input", "Invalid values are rejected with a clear message"],
    ["FR-04", "Assign priority", "Automatic rule or an explicit manual choice"],
    ["FR-05", "View and search", "Keyword, status, category, priority and overdue filters"],
    ["FR-06", "Update a task", "Selected fields change and persist"],
    ["FR-07", "Mark complete", "Status, completion date and actual minutes are stored"],
    ["FR-08", "Delete a task", "The task is removed after confirmation"],
    ["FR-09", "Persist to CSV", "Every change survives a restart"],
    ["FR-10", "Analyse and report", "Metrics, five charts and a dashboard are produced"],
], widths=["9%", "31%", "60%"])}

<div class="keep">
<h2>{an("ANCHS23")}2.3 Non-Functional Requirements</h2>
{table("ANCHT23", "2.3", "Non-functional requirements", ["ID", "Quality", "Requirement"], [
    ["NFR-01", "Usability", "Main flows are reachable from the numbered menu"],
    ["NFR-02", "Reliability", "A failed write never leaves a partial CSV"],
    ["NFR-03", "Data integrity", "Every saved record is validated first"],
    ["NFR-04", "Portability", "Runs on Windows, macOS and Linux with Python 3.10+"],
    ["NFR-05", "Performance", "40 records load and analyse in under two seconds"],
    ["NFR-06", "Maintainability", "Single-responsibility modules with type hints"],
    ["NFR-07", "Testability", "Core logic runs without the interactive menu"],
    ["NFR-08", "Privacy", "Data stays local; nothing is transmitted"],
], widths=["10%", "20%", "70%"])}
</div>

<h2>{an("ANCHS24")}2.4 Platform Requirements</h2>
{table("ANCHT24", "2.4", "Platform requirements", ["Component", "Minimum", "Used here"], [
    ["Operating system", "Windows 10, macOS 12 or modern Linux", "Windows 11"],
    ["Python", "3.10 or newer", "3.14.7"],
    ["Pandas", "1.5 or newer", "3.0.6"],
    ["Matplotlib", "3.6 or newer", "3.11.2"],
    ["Memory", "4 GB RAM", "16 GB RAM"],
    ["Disk space", "100 MB free", "Under 50 MB"],
], widths=["24%", "46%", "30%"])}""")

    # Chapter 3
    H.append(f"""
<h1 class="chapter">{an("ANCHCH3")}<span class="num">3.</span>System Design</h1>

<h2>{an("ANCHS31")}3.1 Architecture</h2>
<p>KaryaDrishti uses a layered design. The presentation layer collects input and formats output; the application layer enforces task rules; the analysis layer converts records into metrics; and the storage layer owns all file access.</p>
<div class="arch">
  {an("ANCHF31")}
  <div class="arch-layer"><div class="arch-name">Presentation layer</div><div class="arch-files">main.py · cli.py · display.py</div></div>
  <div class="arch-arrow">&#9660;</div>
  <div class="arch-layer alt"><div class="arch-name">Application layer</div><div class="arch-files">task_manager.py · models.py · exceptions.py</div></div>
  <div class="arch-arrow">&#9660;</div>
  <div class="arch-layer"><div class="arch-name">Analysis and reporting layer</div><div class="arch-files">analytics.py · charts.py · reports.py</div></div>
  <div class="arch-arrow">&#9660;</div>
  <div class="arch-layer data"><div class="arch-name">Storage layer</div><div class="arch-files">storage.py · data/tasks.csv · data/sample_tasks.csv</div></div>
</div>
<p class="small center">Figure 3.1: Layered architecture. Each layer depends only on the layer below it.</p>
<p>The menu never edits CSV rows directly. It calls task-manager methods, which validate the complete task and then ask storage to save the collection. The analyser reads the same file, so analysis always reflects the saved state.</p>

<h2>{an("ANCHS32")}3.2 Modules</h2>
{table("ANCHT31", "3.1", "Module responsibilities", ["Module", "Responsibility", "Key functions or classes"], [
    ["config.py", "Paths, categories, priorities, statuses and fields", "Constants"],
    ["models.py", "Task dataclass, parsing, validation and priority", "Task, auto_priority, validate_task"],
    ["storage.py", "CSV loading, atomic saving, backup, bad rows", "CSVStorage.load, CSVStorage.save"],
    ["task_manager.py", "CRUD, search, filters and persistence", "add_task, update_task, mark_completed, delete_task"],
    ["analytics.py", "Pandas metrics, summaries and insights", "ProductivityAnalyzer"],
    ["charts.py", "Five Matplotlib charts", "ChartGenerator.generate_all"],
    ["reports.py", "Text reports and HTML dashboard", "write_summary, write_insights, write_dashboard"],
    ["cli.py", "Menu, prompts, flags and demo orchestration", "ProductivityCLI.run"],
], widths=["18%", "40%", "42%"])}

<h2>{an("ANCHS33")}3.3 Data Model</h2>
<p>A single <code>Task</code> entity holds descriptive, scheduling, effort and state fields. The CSV file mirrors the dataclass exactly.</p>
{table("ANCHT32", "3.2", "Task data dictionary", ["Field", "Type", "Rule"], [
    ["task_id", "Text", "Unique identifier such as T0001"],
    ["title", "Text", "Required, 1&ndash;100 characters"],
    ["category", "Text", "Work, Study, Health, Personal, Finance or Other"],
    ["priority", "Text", "High, Medium or Low"],
    ["priority_mode", "Text", "auto or manual"],
    ["status", "Text", "Pending, In Progress or Completed"],
    ["created_date / due_date", "Date", "YYYY-MM-DD; due date not before created date"],
    ["completed_date", "Date", "Required when status is Completed"],
    ["estimated / actual minutes", "Integer", "1&ndash;1440"],
], widths=["24%", "12%", "64%"])}

<div class="keep">
<h2>{an("ANCHS34")}3.4 Priority and Storage</h2>
<p>Priority is derived from the days between today and the due date. The rule is deterministic and easy to test at the boundaries.</p>
<table>
<caption><span class="tbl-label">Table 3.3:</span> Automatic priority rules</caption>
<thead><tr><th style="width:36%">Days until due date</th><th style="width:16%">Priority</th><th>Typical situation</th></tr></thead>
<tbody>
<tr><td>2 or fewer (including overdue)</td><td><strong>High</strong></td><td>Due today, tomorrow or already late</td></tr>
<tr><td>3 to 7</td><td><strong>Medium</strong></td><td>Due later this week</td></tr>
<tr><td>8 or more</td><td><strong>Low</strong></td><td>Planned for a later week</td></tr>
</tbody></table>
<p>Writes are atomic. The storage layer validates every task, copies the previous file to a backup, writes to a temporary file and then replaces the original with <code>os.replace</code>. If a write fails, the previous data remains intact.</p>
{code('''temp_path = self.path.with_name(f"{self.path.name}.tmp")
with temp_path.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
    writer.writeheader()
    for task in tasks:
        writer.writerow(task.to_dict())
os.replace(temp_path, self.path)''')}
<p>On load each row is converted and validated. A malformed row is skipped with a warning rather than stopping the application, so one bad date never hides the remaining records.</p>
</div>""")

    # Chapter 4
    H.append(f"""
<h1 class="chapter">{an("ANCHCH4")}<span class="num">4.</span>Implementation</h1>

<h2>{an("ANCHS41")}4.1 Technology and Structure</h2>
{table("ANCHT41", "4.1", "Technology stack", ["Layer", "Technology", "Why it was selected"], [
    ["Language", "Python 3.14.7", "Readable, available and well suited to data work"],
    ["Storage", "CSV and the csv module", "Transparent, portable and readable by Pandas"],
    ["Analysis", "Pandas 3.0.6", "Grouping, date handling and aggregation"],
    ["Charts", "Matplotlib 3.11.2", "Reliable static charts with full labelling"],
    ["Dashboard", "HTML and CSS", "Self-contained output for any browser"],
    ["Testing", "unittest", "Built into Python; no extra dependency"],
], widths=["18%", "26%", "56%"])}
<p>The repository is organised by responsibility. The entry point is small and the logic lives in modules that the tests import directly.</p>
{code('''python-productivity-capstone/
  main.py                  single entry point
  src/
    config.py              paths and fixed vocabularies
    models.py              Task model and validation
    storage.py             CSV load and atomic save
    task_manager.py        CRUD, search and filters
    analytics.py           Pandas metrics and insights
    charts.py              five Matplotlib charts
    reports.py             text reports and HTML dashboard
    cli.py                 menu and command-line flags
  data/  charts/  reports/  evidence/  tests/  docs/''')}

<h2>{an("ANCHS42")}4.2 Task Management Screens</h2>
<p>The main menu is the single entry point. It shows the record count and the status split before the user chooses an option.</p>
{figure("ANCHF41", "4.1", "Main menu of KaryaDrishti", "menu.png", width="60%")}
<p>The task table is sorted by due date and then priority, showing identifier, title, category, priority, status, dates and effort at a glance.</p>
{figure("ANCHF42", "4.2", "Task list with sample records", "task_table.png", width="64%")}

<h2>{an("ANCHS43")}4.3 Validation Screens</h2>
<p>Adding a task collects a title, description, category, optional manual priority, dates, estimate, tags and status. Pressing Enter accepts each default.</p>
{figure("ANCHF43", "4.3", "Adding a task with automatic priority", "add_task.png", width="60%")}
<p>Invalid input is rejected before anything is saved. The following capture shows the messages produced by the validation demonstration.</p>
{figure("ANCHF44", "4.4", "Validation and exception handling", "validation.png", width="64%")}

<h2>{an("ANCHS44")}4.4 Analysis and Charts</h2>
<p>The analyser uses Pandas boolean masks so the calculations stay readable and avoid row-by-row loops. Completion, overdue and on-time flags are derived once and then reused by every summary. Five Matplotlib charts answer five different questions: weekly trend, category mix, status by priority, completion rate by category and workload. All charts are written to <code>charts/</code> and embedded in the dashboard.</p>
<table>
<caption><span class="tbl-label">Table 4.2:</span> Fields and measures derived by the analyser</caption>
<thead><tr><th style="width:30%">Derived field</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td>completed flag</td><td>True when the status is Completed</td></tr>
<tr><td>overdue flag</td><td>True when the due date has passed and the task is open</td></tr>
<tr><td>on-time flag</td><td>True when completion date is on or before the due date</td></tr>
<tr><td>turnaround</td><td>Days between the created and completed dates</td></tr>
<tr><td>weekly trend</td><td>Created and completed counts grouped by week</td></tr>
<tr><td>productivity score</td><td>Weighted blend of completion, on-time and overdue control</td></tr>
</tbody></table>""")

    # Chapter 5
    H.append(f"""
<h1 class="chapter">{an("ANCHCH5")}<span class="num">5.</span>Results and Discussion</h1>

<h2>{an("ANCHS51")}5.1 Overall Metrics</h2>
<p>The deterministic dataset contains 40 tasks across six categories and nine weeks. The application reports the following results.</p>
<div class="kpi-grid">
  <div class="kpi"><div class="label">Completion</div><div class="value">80.0%</div><div class="sub">32 of 40 tasks</div></div>
  <div class="kpi"><div class="label">On time</div><div class="value">93.8%</div><div class="sub">30 of 32 completed</div></div>
  <div class="kpi"><div class="label">Overdue</div><div class="value">8</div><div class="sub">20.0% of tasks</div></div>
  <div class="kpi"><div class="label">Score</div><div class="value">84.8</div><div class="sub">out of 100</div></div>
</div>
{table("ANCHT51", "5.1", "Overall productivity metrics", ["Metric", "Value", "Notes"], [
    ["Total tasks", "40", "Six categories, nine weeks"],
    ["Completed", "32", "80.0% completion rate"],
    ["Pending / in progress", "5 / 3", "Open work at the end of the period"],
    ["On-time rate", "93.8%", "30 of 32 completions on or before the due date"],
    ["Overdue tasks", "8", "20.0% of all tasks"],
    ["Average turnaround", "1.4 days", "Created date to completion date"],
    ["Estimated workload", "44.6 hours", "Sum of estimated minutes"],
    ["Actual workload", "36.5 hours", "Sum of actual minutes on completed tasks"],
    ["Productivity score", "84.8 / 100", "45% completion, 35% on-time, 20% overdue control"],
], widths=["30%", "22%", "48%"])}

<h2>{an("ANCHS52")}5.2 Visual Analysis</h2>
<p>The trend chart compares tasks created with tasks completed in each week. A persistent gap indicates that work arrives faster than it is finished.</p>
{figure("ANCHF45", "4.5", "Weekly task creation and completion trend", "chart_completion_trend.png", width="70%")}
<p>The category chart shows where workload is concentrated. The five active categories each contain eight tasks, which makes comparisons fair.</p>
{figure("ANCHF46", "4.6", "Task distribution by category", "chart_category_distribution.png", width="62%")}

<h2>{an("ANCHS53")}5.3 Summary Tables</h2>
<p>Priority and category summaries show whether high-priority work is actually completed and which categories carry the largest effort.</p>
{table("ANCHT52", "5.2", "Category summary", ["Category", "Total", "Done", "Rate", "On time", "Overdue", "Est. h", "Actual h"], [
    ["Work", "8", "6", "75.0%", "100.0%", "2", "8.9", "5.7"],
    ["Study", "8", "6", "75.0%", "83.3%", "2", "8.9", "7.2"],
    ["Health", "8", "6", "75.0%", "100.0%", "2", "8.9", "6.8"],
    ["Personal", "8", "6", "75.0%", "100.0%", "2", "8.9", "7.3"],
    ["Finance", "8", "8", "100.0%", "87.5%", "0", "8.9", "9.4"],
], widths=["18%", "11%", "10%", "12%", "12%", "11%", "13%", "13%"])}
{table("ANCHT53", "5.3", "Priority summary", ["Priority", "Total", "Pending", "In progress", "Completed", "Rate"], [
    ["High", "8", "0", "0", "8", "100.0%"],
    ["Medium", "16", "0", "3", "13", "81.2%"],
    ["Low", "16", "5", "0", "11", "68.8%"],
], widths=["18%", "14%", "16%", "18%", "18%", "16%"])}

<h2>{an("ANCHS54")}5.4 Discussion</h2>
<p>Completion is strong at 80.0% and the on-time rate is high at 93.8%, but eight overdue tasks and a gap between created and completed work show that capacity is uneven. High-priority tasks were completed in every case, while low-priority tasks account for all five pending items. Finance has the highest completion rate but also the largest actual effort, which suggests that effort and completion are not the same as priority.</p>
<p>The productivity score of 84.8/100 combines completion (45%), on-time performance (35%) and overdue control (20%). The weights are explicit in the code, so the score can be explained and tuned without reverse-engineering a formula.</p>
{figure("ANCHF47", "4.7", "Task status by priority", "chart_priority_status.png", width="60%")}
{figure("ANCHF48", "4.8", "Completion rate by category", "chart_completion_rate_by_category.png", width="60%")}
{figure("ANCHF49", "4.9", "Estimated versus actual workload", "chart_workload_by_category.png", width="60%")}""")

    # Chapter 6
    H.append(f"""
<h1 class="chapter">{an("ANCHCH6")}<span class="num">6.</span>Testing and Validation</h1>

<h2>{an("ANCHS61")}6.1 Test Strategy</h2>
<p>Testing combines 39 automated unit tests with scripted demonstrations and manual menu checks. Automated tests cover models, storage, the task manager and analytics; the menu layer is verified through the captured demonstrations.</p>
{table("ANCHT61", "6.1", "Test coverage by module", ["Module", "Tests", "Focus"], [
    ["models", "12", "Parsing, validation, priority and boundaries"],
    ["storage", "7", "Round trips, backup, bad rows, missing files"],
    ["task_manager", "12", "CRUD, search, filters and persistence"],
    ["analytics", "8", "Metrics, summaries, insights, charts and reports"],
    ["Total", "39", "All passing"],
], widths=["24%", "14%", "62%"])}

<h2>{an("ANCHS62")}6.2 Results and Cases</h2>
<p>The full suite runs in about 1.2 seconds and ends with <strong>OK</strong>. The captured output is shown below.</p>
{figure("ANCHF61", "6.1", "Automated test results", "tests.png", width="72%")}
{table("ANCHT62", "6.2", "Selected test cases", ["Area", "Case", "Expected result"], [
    ["Add task", "Valid task with date and estimate", "Saved with a new ID"],
    ["Validation", "Empty title", "Rejected: title cannot be empty"],
    ["Validation", "Invalid calendar date", "Rejected with a clear message"],
    ["Validation", "Estimate outside 1&ndash;1440", "Rejected at both boundaries"],
    ["Priority", "Due in 0, 2, 3, 7 and 8 days", "High, Medium and Low as specified"],
    ["Storage", "Malformed CSV row", "Row skipped, remaining rows load"],
    ["Storage", "Save failure", "Previous file stays intact"],
    ["Analytics", "Empty dataset", "Metrics and charts are safe"],
], widths=["18%", "42%", "40%"])}
<p>The reliability measures include atomic writes, a backup before overwrite, validation of every record, custom exceptions with friendly messages, logging to <code>logs/app.log</code> and test isolation with temporary directories.</p>

<h2>{an("ANCHS63")}6.3 Reproducibility</h2>
<p>The same evidence can be regenerated from a clean clone. The sample loader writes the 40 deterministic records, the analyser rebuilds the charts and reports, and the test runner repeats the suite.</p>
{code('''python main.py --seed       # load the 40 deterministic tasks
python main.py --analyze    # metrics, charts and dashboard
python main.py --validate-demo
python main.py --test''')}""")

    # Chapter 7
    H.append(f"""
<h1 class="chapter">{an("ANCHCH7")}<span class="num">7.</span>Conclusion and Future Scope</h1>

<h2>{an("ANCHS71")}7.1 Summary of Work</h2>
<p>KaryaDrishti meets the capstone requirements in one integrated application. It manages tasks, stores records in CSV, validates input, handles expected errors, analyses productivity with Pandas and generates labelled visual insights with Matplotlib. On the sample dataset it reports an 80.0% completion rate, a 93.8% on-time rate and a productivity score of 84.8/100.</p>
<p>The project demonstrates a complete data lifecycle: a clear data model, safe storage, rule-based behaviour, reproducible analysis and evidence-backed testing. Because the sample data is deterministic, the same records, metrics and charts can be regenerated from a clean clone.</p>

<h2>{an("ANCHS72")}7.2 Future Scope</h2>
<table>
<caption><span class="tbl-label">Table 7.1:</span> Future enhancements</caption>
<thead><tr><th style="width:26%">Enhancement</th><th>Benefit</th></tr></thead>
<tbody>
<tr><td>SQLite storage</td><td>Faster queries and safer concurrent access for larger datasets</td></tr>
<tr><td>Interactive dashboard</td><td>Filtering and drill-down without regenerating reports</td></tr>
<tr><td>Recurring tasks</td><td>Automatic creation of repeating work</td></tr>
<tr><td>Reminders</td><td>Desktop notifications for near-term deadlines</td></tr>
<tr><td>Trend forecasting</td><td>Simple projections of completion and workload</td></tr>
</tbody></table>
<p>These enhancements extend the same architecture without changing the core rules, which keeps the application easy to explain, test and maintain.</p>

<h2>{an("ANCHS73")}7.3 Key Achievements</h2>
<ul>
  <li>One tested application replaces scattered notes with a single task record.</li>
  <li>Safe CSV storage keeps data readable and recoverable after a failed write.</li>
  <li>Pandas metrics, five charts and a dashboard turn records into decisions.</li>
  <li>39 automated tests and captured traces make the results reproducible.</li>
</ul>""")

    # References + appendix
    H.append(f"""
<h1 class="chapter">{an("ANCHREF")}References</h1>
<ol class="small">
  <li>Python Software Foundation. <em>The Python Tutorial</em>. https://docs.python.org/3/tutorial/</li>
  <li>Python Software Foundation. <em>csv — CSV File Reading and Writing</em>. https://docs.python.org/3/library/csv.html</li>
  <li>Pandas Development Team. <em>Pandas User Guide</em>. https://pandas.pydata.org/docs/user_guide/</li>
  <li>Matplotlib Development Team. <em>Matplotlib Documentation</em>. https://matplotlib.org/stable/</li>
  <li>Python Software Foundation. <em>unittest — Unit Testing Framework</em>. https://docs.python.org/3/library/unittest.html</li>
  <li>Project repository. https://github.com/Somendra-Mishra/python-productivity-capstone</li>
</ol>

<h2 style="margin-top:6mm">{an("ANCHAPP")}Appendix: Evidence Index</h2>
<p>The repository contains the source code, sample data, generated charts, reports, screenshots and captured console traces.</p>
{table("ANCHTA1", "A.1", "Evidence and deliverable index", ["Deliverable", "Location", "Purpose"], [
    ["Application source", "main.py, src/", "Complete implementation"],
    ["Sample data", "data/sample_tasks.csv", "Reproducible 40-record dataset"],
    ["Charts", "charts/", "Five labelled PNG charts"],
    ["Reports", "reports/", "Summary, insights, dashboard"],
    ["Screenshots", "docs/screenshots/", "Menu, table, add, analysis, validation, tests"],
    ["Automated tests", "tests/", "39 unit tests"],
    ["Console traces", "evidence/", "Captured demo and test output"],
    ["Design and tests", "docs/PLAN.md, docs/TEST_CASES.md", "Design document and test matrix"],
], widths=["26%", "36%", "38%"])}
<p class="small">Reproducibility: from a clean clone run <code>python main.py --seed</code>, then <code>python main.py --analyze</code>. The same 40 records, metrics and charts are produced. Run <code>python main.py --test</code> to confirm the 39 tests.</p>
<p class="small center" style="margin-top:8mm">— End of report —</p>""")

    H.append("</body></html>")
    return "\n".join(H)


def find_chrome() -> Path | None:
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def print_pdf(html_text: str, pdf_path: Path) -> None:
    REPORT_HTML.write_text(html_text, encoding="utf-8")
    chrome = find_chrome()
    if chrome is None:
        raise RuntimeError("Chrome or Edge was not found.")
    command = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--allow-file-access-from-files",
        "--virtual-time-budget=15000",
        f"--print-to-pdf={pdf_path}",
        REPORT_HTML.resolve().as_uri(),
    ]
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if not pdf_path.exists():
        raise RuntimeError(f"PDF was not created.\n{result.stderr[-2000:]}")


def resolve_pages(pdf_path: Path) -> dict[str, str]:
    document = pymupdf.open(pdf_path)
    found: dict[str, int] = {}
    keys = [k for _l, _t, k in TOC] + [k for k, _n, _c in FIGURES] + [k for k, _n, _c in TABLES]
    for key in keys:
        for index, page in enumerate(document):
            if page.search_for(key):
                found[key] = index
                break
    return {key: str(index + 1) for key, index in found.items()}


def stamp_pdf(source: Path, destination: Path) -> None:
    document = pymupdf.open(source)
    total = len(document)
    for index, page in enumerate(document):
        if index == 0:
            continue
        width = page.rect.width
        left = 50
        right = width - 50
        y_line = page.rect.height - 30
        y_text = page.rect.height - 18
        page.draw_line(
            pymupdf.Point(left, y_line), pymupdf.Point(right, y_line),
            color=(0.75, 0.75, 0.75), width=0.5,
        )
        left_text = f"{STUDENT}  |  {ROLL}"
        center_text = "KaryaDrishti"
        right_text = f"Page {index + 1}"
        page.insert_text((left, y_text), left_text, fontsize=7, fontname="helv", color=(0.42, 0.42, 0.42))
        center_width = pymupdf.get_text_length(center_text, fontname="helv", fontsize=7)
        page.insert_text(((width - center_width) / 2, y_text), center_text, fontsize=7, fontname="helv", color=(0.42, 0.42, 0.42))
        right_width = pymupdf.get_text_length(right_text, fontname="helv", fontsize=7)
        page.insert_text((right - right_width, y_text), right_text, fontsize=7, fontname="helv", color=(0.42, 0.42, 0.42))
    document.set_metadata({
        "title": "KaryaDrishti - Capstone Report",
        "author": STUDENT,
        "subject": "Task management, Pandas analysis and Matplotlib visualisation",
        "keywords": "Python, Pandas, Matplotlib, CSV, task management, productivity",
        "creator": "KaryaDrishti",
    })
    document.save(destination, garbage=4, deflate=True)
    document.close()
    print(f"[OK] pages={total} size={destination.stat().st_size/1024/1024:.2f} MB")
    print(f"[OK] {destination}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prepare_assets()
    temp_dir = Path(tempfile.gettempdir()) / "opencode" / "karya_report"
    temp_dir.mkdir(parents=True, exist_ok=True)
    pass1 = temp_dir / "pass1.pdf"
    pass2 = temp_dir / "pass2.pdf"

    print("[1/4] Building first pass...")
    print_pdf(build_html({}), pass1)
    pages = resolve_pages(pass1)
    print(f"[2/4] Resolved {len(pages)} anchors.")

    print("[3/4] Building final pass...")
    print_pdf(build_html(pages), pass2)

    print("[4/4] Stamping footers and page numbers...")
    stamp_pdf(pass2, OUT_PDF)
    shutil.copy2(OUT_PDF, DOCS / "KaryaDrishti_Report.pdf")
    print(f"[OK] Repository copy: {DOCS / 'KaryaDrishti_Report.pdf'}")


if __name__ == "__main__":
    main()
