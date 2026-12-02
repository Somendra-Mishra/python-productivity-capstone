"""Build a polished, submission-ready capstone report PDF.

The report is written as HTML, printed to PDF with headless Chrome, then
stamped with page numbers and footers using PyMuPDF.  A two-pass build is
used so the table of contents contains real page numbers.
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
ASSETS = DOCS / "report_assets"
SCREENSHOTS = DOCS / "screenshots"
CHARTS = ROOT / "charts"
OUT_DIR = Path(r"C:\Users\somen\OneDrive\Desktop\python.capstone")
OUT_PDF = OUT_DIR / "Somendra_Mishra_2601060088_Capstone_Report.pdf"
REPORT_HTML = DOCS / "submission_report.html"

STUDENT = "Somendra Mishra"
ROLL = "2601060088"
COURSE = "BCA (AI &amp; DS)"
SECTION = "C"
REPORT_DATE = "02 December 2026"
REPO = "https://github.com/Somendra-Mishra/python-productivity-capstone"
PROFILE = "https://github.com/Somendra-Mishra"

# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------

CSS = r"""
@page {
  size: A4;
  margin: 20mm 18mm 18mm 18mm;
}
* { box-sizing: border-box; }
html {
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
body {
  margin: 0;
  color: #1a1a1a;
  font-family: "Segoe UI", "Calibri", Arial, sans-serif;
  font-size: 10.4pt;
  line-height: 1.55;
}
p { margin: 0 0 7pt; text-align: justify; }
h1, h2, h3 {
  font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
  color: #1a1a1a;
}
h1.chapter {
  font-size: 21pt;
  line-height: 1.15;
  margin: 0 0 5mm;
  padding-bottom: 2.6mm;
  border-bottom: 2.2pt solid #444444;
  page-break-before: always;
}
h1.chapter .num { color: #444444; margin-right: 3mm; }
h1.front-title {
  font-size: 23pt;
  margin: 0 0 6mm;
  padding-bottom: 2.6mm;
  border-bottom: 2.2pt solid #444444;
}
h2 {
  font-size: 13.6pt;
  margin: 7mm 0 2.6mm;
  page-break-after: avoid;
}
h3 {
  font-size: 11.2pt;
  margin: 5mm 0 2mm;
  color: #333333;
  page-break-after: avoid;
}
.lead { font-size: 11pt; color: #444444; }
ul, ol { margin: 0 0 7pt 4mm; padding-left: 5mm; }
li { margin-bottom: 2.2pt; }
strong { color: #111111; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 2.5mm 0 5mm;
  font-size: 8.7pt;
  page-break-inside: avoid;
}
thead { display: table-header-group; }
th {
  background: #ececec;
  color: #1a1a1a;
  text-align: left;
  font-weight: 600;
  font-size: 8.5pt;
}
th, td {
  border: 0.6pt solid #cccccc;
  padding: 2.1mm 2.3mm;
  vertical-align: top;
}
tbody tr:nth-child(even) td { background: #f7f7f7; }
td.num, th.num { text-align: right; }
caption {
  caption-side: top;
  text-align: left;
  font-size: 8.9pt;
  color: #555555;
  padding: 0 0 1.8mm;
}
.tbl-label { color: #1a1a1a; font-weight: 700; }
figure {
  margin: 3mm 0 5mm;
  page-break-inside: avoid;
  text-align: center;
}
figure img {
  max-width: 100%;
  border: 0.6pt solid #d0d0d0;
}
figcaption {
  font-size: 8.8pt;
  color: #555555;
  margin-top: 1.8mm;
  text-align: center;
}
.fig-label { color: #1a1a1a; font-weight: 700; }
.code {
  background: #1b1b1b;
  color: #e9e9e9;
  border-radius: 1.8mm;
  padding: 3mm 4mm;
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.1pt;
  line-height: 1.48;
  white-space: pre-wrap;
  page-break-inside: avoid;
  margin: 2.5mm 0 5mm;
}
.code .c { color: #a6a6a6; }
.note {
  background: #f2f2f2;
  border-left: 3.2pt solid #444444;
  padding: 3mm 4mm;
  margin: 3mm 0 5mm;
  font-size: 9.5pt;
  page-break-inside: avoid;
}
.warn {
  background: #f4f4f4;
  border-left: 3.2pt solid #777777;
  padding: 3mm 4mm;
  margin: 3mm 0 5mm;
  font-size: 9.5pt;
  page-break-inside: avoid;
}
.kpi-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 2.6mm;
  margin: 3mm 0 5mm;
}
.kpi {
  flex: 1 1 30%;
  border: 0.6pt solid #d0d0d0;
  border-top: 2.4pt solid #444444;
  background: #fbfbfb;
  padding: 2.6mm 3mm;
}
.kpi .label {
  font-size: 7.2pt;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #777777;
}
.kpi .value {
  font-size: 15.5pt;
  font-weight: 700;
  color: #1a1a1a;
  line-height: 1.25;
}
.kpi .sub { font-size: 7.6pt; color: #777777; }
.anchor {
  font-size: 1px;
  color: #ffffff;
  line-height: 0;
  letter-spacing: 0;
}
.front { page-break-after: always; }
.no-break { page-break-after: auto; }
.signature-block {
  display: flex;
  justify-content: space-between;
  gap: 20mm;
  margin-top: 26mm;
}
.signature-block > div { flex: 1; }
.sig-line {
  border-top: 0.8pt solid #444444;
  margin-bottom: 2mm;
}
.sig-label { font-weight: 700; color: #1a1a1a; font-size: 9.5pt; }
.sig-sub { font-size: 8.6pt; color: #666666; }
.front-kicker {
  font-size: 8.5pt;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: #444444;
  font-weight: 700;
  margin-bottom: 2mm;
}
.meta-table td { border: 0; padding: 1.2mm 0; font-size: 9.5pt; }
.meta-table td:first-child { color: #666666; width: 42mm; }
.toc-row {
  display: flex;
  align-items: baseline;
  gap: 2mm;
  margin: 0 0 1.5mm;
}
.toc-l1 { font-size: 9.9pt; font-weight: 600; color: #1a1a1a; margin-top: 2.4mm; }
.toc-l2 { font-size: 9.1pt; color: #444444; margin-left: 7mm; }
.toc-title { max-width: 148mm; }
.toc-dots { flex: 1; border-bottom: 0.7pt dotted #bbbbbb; margin: 0 2mm 1.4mm; }
.toc-page { width: 12mm; text-align: right; font-variant-numeric: tabular-nums; }
.list-table { font-size: 9pt; }
.list-table td { border: 0; border-bottom: 0.5pt solid #e5e5e5; padding: 1.5mm 1mm; }
.list-table td:first-child { width: 14mm; color: #444444; font-weight: 700; }
.list-table td:last-child { width: 14mm; text-align: right; color: #666666; }
.arch { margin: 3mm 0 5mm; page-break-inside: avoid; }
.arch-layer {
  border: 0.8pt solid #cccccc;
  border-left: 4pt solid #444444;
  background: #f8f8f8;
  padding: 2.8mm 4mm;
  border-radius: 1.4mm;
}
.arch-layer.alt { border-left-color: #333333; }
.arch-layer.data { border-left-color: #777777; }
.arch-name { font-weight: 700; color: #1a1a1a; font-size: 9.8pt; }
.arch-files {
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.1pt;
  color: #666666;
  margin-top: 0.8mm;
}
.arch-arrow { text-align: center; color: #444444; font-size: 9pt; margin: 1mm 0; }
.flow { margin: 3mm 0 5mm; page-break-inside: avoid; }
.flow-step {
  border: 0.8pt solid #cccccc;
  background: #f8f8f8;
  border-radius: 1.4mm;
  padding: 2.4mm 3.5mm;
  font-size: 9.2pt;
}
.flow-num {
  display: inline-block;
  width: 5.6mm;
  height: 5.6mm;
  line-height: 5.6mm;
  text-align: center;
  border-radius: 50%;
  background: #444444;
  color: #ffffff;
  font-weight: 700;
  font-size: 8pt;
  margin-right: 2.5mm;
}
.flow-arrow { text-align: center; color: #444444; font-size: 8pt; line-height: 1; margin: 1.1mm 0; }
.chart-note { font-size: 8.6pt; color: #666666; text-align: center; margin-top: -2mm; margin-bottom: 4mm; }
.cover {
  height: 252mm;
  background: linear-gradient(145deg, #101010 0%, #1a1a1a 55%, #333333 100%);
  color: #ffffff;
  padding: 18mm 17mm 14mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  page-break-after: always;
  position: relative;
  overflow: hidden;
}
.cover:after {
  content: "";
  position: absolute;
  right: -28mm;
  top: 70mm;
  width: 90mm;
  height: 90mm;
  border: 1.2pt solid rgba(255,255,255,0.14);
  border-radius: 50%;
}
.cover:before {
  content: "";
  position: absolute;
  right: -10mm;
  top: 92mm;
  width: 54mm;
  height: 54mm;
  border: 1.2pt solid rgba(255,255,255,0.10);
  border-radius: 50%;
}
.cover-top { position: relative; z-index: 2; }
.cover-eyebrow {
  font-size: 9pt;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: #d0d0d0;
  font-weight: 700;
}
.cover-rule { width: 34mm; height: 1.4pt; background: #d0d0d0; margin-top: 4mm; }
.cover-main { position: relative; z-index: 2; margin-top: 8mm; }
.cover-kicker {
  font-size: 9.5pt;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #c8c8c8;
  margin-bottom: 5mm;
}
.cover h1 {
  color: #ffffff;
  font-size: 31pt;
  line-height: 1.1;
  margin: 0 0 5mm;
  border: 0;
  letter-spacing: -0.01em;
}
.cover-sub {
  font-size: 12.2pt;
  line-height: 1.5;
  color: #e0e0e0;
  max-width: 138mm;
}
.cover-card {
  position: relative;
  z-index: 2;
  background: rgba(255,255,255,0.09);
  border: 0.8pt solid rgba(255,255,255,0.22);
  border-left: 3pt solid #d0d0d0;
  padding: 6mm 7mm;
  max-width: 126mm;
}
.cover-card-title {
  font-size: 7.8pt;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: #c8c8c8;
  margin-bottom: 2mm;
}
.cover-name { font-size: 16pt; font-weight: 700; color: #ffffff; }
.cover-meta { font-size: 9.4pt; color: #e0e0e0; margin-top: 1mm; }
.cover-bottom {
  position: relative;
  z-index: 2;
  border-top: 0.8pt solid rgba(255,255,255,0.22);
  padding-top: 4mm;
  font-size: 8.6pt;
  color: #d8d8d8;
  display: flex;
  justify-content: space-between;
  gap: 8mm;
}
.cover-bottom > div:first-child { white-space: nowrap; }
.cover-url {
  font-family: Consolas, "Courier New", monospace;
  font-size: 7pt;
  color: #d0d0d0;
  white-space: nowrap;
}
.keep { page-break-inside: avoid; }
.small { font-size: 8.6pt; color: #666666; }
.center { text-align: center; }
"""

# ---------------------------------------------------------------------------
# Assets
# ---------------------------------------------------------------------------


def _resize(src: Path, dest: Path, width: int = 1200, grayscale: bool = False) -> None:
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

    # Split the tall analysis screenshot after the weekly trend table.
    analysis = Image.open(SCREENSHOTS / "04_analysis_summary.png").convert("RGB")
    analysis.crop((0, 0, analysis.width, 1670)).save(ASSETS / "analysis_1.png", "PNG", optimize=True)
    analysis.crop((0, 1655, analysis.width, analysis.height)).save(ASSETS / "analysis_2.png", "PNG", optimize=True)
    _resize(ASSETS / "analysis_1.png", ASSETS / "analysis_1.png", grayscale=True)
    _resize(ASSETS / "analysis_2.png", ASSETS / "analysis_2.png", grayscale=True)

    # Split the dashboard at section boundaries.
    dashboard = Image.open(SCREENSHOTS / "07_dashboard.png").convert("RGB")
    cuts = [(0, 1180), (1180, 2687), (2687, dashboard.height)]
    for index, (top, bottom) in enumerate(cuts, start=1):
        part = dashboard.crop((0, top, dashboard.width, bottom))
        path = ASSETS / f"dashboard_{index}.png"
        part.save(path, "PNG", optimize=True)
        _resize(path, path, grayscale=True)

    for chart in sorted(CHARTS.glob("*.png")):
        _resize(chart, ASSETS / f"chart_{chart.stem}.png")


# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------


def an(key: str) -> str:
    return f'<span class="anchor">{key}</span>'


def figure(key: str, number: str, caption: str, asset: str, width: str = "100%", max_height: str | None = None) -> str:
    style = f"width:{width};"
    if max_height:
        style += f"max-height:{max_height};"
    src = (ASSETS / asset).as_uri()
    return (
        f'<figure>{an(key)}<img src="{src}" style="{style}">'
        f'<figcaption><span class="fig-label">Figure {number}:</span> {caption}</figcaption></figure>'
    )


def table(
    key: str,
    number: str,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    num_cols: tuple[int, ...] = (),
    widths: list[str] | None = None,
) -> str:
    head = "".join(
        f'<th class="{"num" if i in num_cols else ""}"'
        + (f' style="width:{widths[i]}"' if widths else "")
        + f">{cell}</th>"
        for i, cell in enumerate(headers)
    )
    body = []
    for row in rows:
        cells = "".join(
            f'<td class="{"num" if i in num_cols else ""}">{cell}</td>'
            for i, cell in enumerate(row)
        )
        body.append(f"<tr>{cells}</tr>")
    return (
        f'<div>{an(key)}<table><caption><span class="tbl-label">Table {number}:</span> {caption}</caption>'
        f"<thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"
    )


def code(text: str) -> str:
    return f'<div class="code">{html.escape(text.strip())}</div>'


# ---------------------------------------------------------------------------
# Report content
# ---------------------------------------------------------------------------

CATEGORY_ROWS = [
    ["Work", "8", "6", "75.0%", "100.0%", "2", "8.9", "5.7", "56.7"],
    ["Study", "8", "6", "75.0%", "83.3%", "2", "8.9", "7.2", "72.5"],
    ["Health", "8", "6", "75.0%", "100.0%", "2", "8.9", "6.8", "68.3"],
    ["Personal", "8", "6", "75.0%", "100.0%", "2", "8.9", "7.3", "73.3"],
    ["Finance", "8", "8", "100.0%", "87.5%", "0", "8.9", "9.4", "70.6"],
    ["Other", "0", "0", "0.0%", "0.0%", "0", "0.0", "0.0", "0.0"],
]

PRIORITY_ROWS = [
    ["High", "8", "0", "0", "8", "100.0%"],
    ["Medium", "16", "0", "3", "13", "81.2%"],
    ["Low", "16", "5", "0", "11", "68.8%"],
]

WEEK_ROWS = [
    ["05 Oct 2026", "4", "3"],
    ["12 Oct 2026", "5", "4"],
    ["19 Oct 2026", "5", "3"],
    ["26 Oct 2026", "5", "3"],
    ["02 Nov 2026", "4", "3"],
    ["09 Nov 2026", "5", "4"],
    ["16 Nov 2026", "5", "4"],
    ["23 Nov 2026", "5", "5"],
    ["30 Nov 2026", "2", "3"],
]

TOC = [
    (0, "Declaration", "ANCHDECL"),
    (0, "Certificate", "ANCHCERT"),
    (0, "Acknowledgement", "ANCHACK"),
    (0, "List of Figures and Tables", "ANCHLOF"),
    (0, "Abstract", "ANCHABS"),
    (0, "1. Introduction", "ANCHCH1"),
    (1, "1.1 Background", "ANCHS11"),
    (1, "1.2 Problem Statement", "ANCHS12"),
    (1, "1.3 Objectives", "ANCHS13"),
    (1, "1.4 Scope", "ANCHS14"),
    (1, "1.5 Methodology", "ANCHS15"),
    (1, "1.6 Organisation of the Report", "ANCHS16"),
    (0, "2. Requirement Analysis", "ANCHCH2"),
    (1, "2.1 Existing Systems and Their Limitations", "ANCHS21"),
    (1, "2.2 Proposed System", "ANCHS22"),
    (1, "2.3 Functional Requirements", "ANCHS23"),
    (1, "2.4 Non-Functional Requirements", "ANCHS24"),
    (1, "2.5 Feasibility Study", "ANCHS25"),
    (1, "2.6 Software and Hardware Requirements", "ANCHS26"),
    (0, "3. System Design", "ANCHCH3"),
    (1, "3.1 System Architecture", "ANCHS31"),
    (1, "3.2 Module Design", "ANCHS32"),
    (1, "3.3 Data Model", "ANCHS33"),
    (1, "3.4 Process Flow", "ANCHS34"),
    (1, "3.5 Priority Assignment Logic", "ANCHS35"),
    (1, "3.6 Storage Design", "ANCHS36"),
    (1, "3.7 Interface Design", "ANCHS37"),
    (0, "4. Implementation", "ANCHCH4"),
    (1, "4.1 Technology Stack", "ANCHS41"),
    (1, "4.2 Project Structure", "ANCHS42"),
    (1, "4.3 Task Management Module", "ANCHS43"),
    (1, "4.4 Validation and Exception Handling", "ANCHS44"),
    (1, "4.5 Productivity Analysis with Pandas", "ANCHS45"),
    (1, "4.6 Visualisation with Matplotlib", "ANCHS46"),
    (1, "4.7 Dashboard and Report Generation", "ANCHS47"),
    (0, "5. Results and Discussion", "ANCHCH5"),
    (1, "5.1 Dataset Overview", "ANCHS51"),
    (1, "5.2 Overall Productivity Metrics", "ANCHS52"),
    (1, "5.3 Category Analysis", "ANCHS53"),
    (1, "5.4 Priority Analysis", "ANCHS54"),
    (1, "5.5 Weekly Trend Analysis", "ANCHS55"),
    (1, "5.6 Workload Analysis", "ANCHS56"),
    (1, "5.7 Productivity Score", "ANCHS57"),
    (1, "5.8 Discussion and Recommendations", "ANCHS58"),
    (0, "6. Testing and Validation", "ANCHCH6"),
    (1, "6.1 Testing Strategy", "ANCHS61"),
    (1, "6.2 Test Environment", "ANCHS62"),
    (1, "6.3 Automated Test Results", "ANCHS63"),
    (1, "6.4 Functional Test Cases", "ANCHS64"),
    (1, "6.5 Boundary and Invalid-Input Tests", "ANCHS65"),
    (1, "6.6 Exception-Handling Demonstration", "ANCHS66"),
    (1, "6.7 Reliability Measures", "ANCHS67"),
    (0, "7. Conclusion and Future Scope", "ANCHCH7"),
    (1, "7.1 Summary of Work", "ANCHS71"),
    (1, "7.2 Objectives Achieved", "ANCHS72"),
    (1, "7.3 Learning Outcomes", "ANCHS73"),
    (1, "7.4 Future Scope", "ANCHS74"),
    (0, "References", "ANCHREF"),
    (0, "Appendix A: User Manual", "ANCHAPPA"),
    (0, "Appendix B: Sample Data", "ANCHAPPB"),
    (0, "Appendix C: Evidence Index", "ANCHAPPC"),
]

FIGURES = [
    ("ANCHF31", "3.1", "Layered architecture of the application"),
    ("ANCHF32", "3.2", "Task lifecycle and data flow"),
    ("ANCHF41", "4.1", "Main menu of the application"),
    ("ANCHF42", "4.2", "Task list with 40 sample records"),
    ("ANCHF43", "4.3", "Adding a task with automatic priority"),
    ("ANCHF44", "4.4", "Validation and exception-handling demonstration"),
    ("ANCHF45", "4.5", "Weekly task creation and completion trend"),
    ("ANCHF46", "4.6", "Task distribution by category"),
    ("ANCHF47", "4.7", "Task status by priority"),
    ("ANCHF48", "4.8", "Completion rate by category"),
    ("ANCHF49", "4.9", "Estimated versus actual workload"),
    ("ANCHF410", "4.10", "Dashboard overview and headline metrics"),
    ("ANCHF411", "4.11", "Dashboard visual insights"),
    ("ANCHF412", "4.12", "Dashboard summary tables"),
    ("ANCHF51", "5.1", "Productivity analysis console output (part 1)"),
    ("ANCHF52", "5.2", "Productivity analysis console output (part 2)"),
    ("ANCHF61", "6.1", "Automated test results"),
]

TABLES = [
    ("ANCHT21", "2.1", "Limitations of common task-tracking approaches"),
    ("ANCHT22", "2.2", "Functional requirements"),
    ("ANCHT23", "2.3", "Non-functional requirements"),
    ("ANCHT24", "2.4", "Software and hardware requirements"),
    ("ANCHT31", "3.1", "Module responsibilities"),
    ("ANCHT32", "3.2", "Task data dictionary"),
    ("ANCHT33", "3.3", "Automatic priority rules"),
    ("ANCHT34", "3.4", "Main menu design"),
    ("ANCHT41", "4.1", "Technology stack"),
    ("ANCHT51", "5.1", "Dataset composition"),
    ("ANCHT52", "5.2", "Overall productivity metrics"),
    ("ANCHT53", "5.3", "Category summary"),
    ("ANCHT54", "5.4", "Priority summary"),
    ("ANCHT55", "5.5", "Weekly creation and completion trend"),
    ("ANCHT56", "5.6", "Objectives and outcomes"),
    ("ANCHT61", "6.1", "Automated test coverage by module"),
    ("ANCHT62", "6.2", "Selected functional test cases"),
    ("ANCHT63", "6.3", "Boundary and invalid-input tests"),
    ("ANCHT64", "6.4", "Exception-handling demonstration"),
    ("ANCHT71", "7.1", "Future enhancements"),
    ("ANCHTB1", "B.1", "Sample task records"),
    ("ANCHTC1", "C.1", "Evidence and deliverable index"),
]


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


def list_rows(items, pages: dict[str, str]) -> str:
    rows = []
    for key, number, caption in items:
        label = pages.get(key, "—")
        rows.append(
            f'<tr><td>{number}</td><td>{caption}</td><td>{label}</td></tr>'
        )
    return "".join(rows)


def build_html(pages: dict[str, str]) -> str:
    H: list[str] = []
    H.append(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capstone Report — {STUDENT}</title>
<style>{CSS}</style>
</head>
<body>""")

    # ------------------------------------------------------------------ cover
    H.append(f"""
<div class="cover">
  <div class="cover-top">
    <div class="cover-eyebrow">Capstone Project Report</div>
    <div class="cover-rule"></div>
  </div>
  <div class="cover-main">
    <div class="cover-kicker">Python &middot; Data Analysis &middot; Visualisation</div>
    <h1>Python Productivity<br>Management System</h1>
    <div class="cover-sub">Design, implementation and analysis of a task management and productivity insights application</div>
  </div>
  <div class="cover-card">
    <div class="cover-card-title">Submitted by</div>
    <div class="cover-name">{STUDENT}</div>
    <div class="cover-meta">Roll No. {ROLL} &middot; {COURSE} &middot; Section {SECTION}</div>
    <div class="cover-meta">Academic Year 2026&ndash;27</div>
  </div>
  <div class="cover-bottom">
    <div>Department of Computer Applications</div>
    <div class="cover-url">github.com/Somendra-Mishra/python-productivity-capstone</div>
  </div>
</div>""")

    # ------------------------------------------------------------ declaration
    H.append(f"""
<section class="front">
  {an("ANCHDECL")}
  <div class="front-kicker">Capstone Project</div>
  <h1 class="front-title">Declaration</h1>
  <p>I hereby declare that the project report entitled <strong>&ldquo;Python Productivity Management System&rdquo;</strong>, submitted in partial fulfilment of the requirements for the award of the degree of Bachelor of Computer Applications (Artificial Intelligence and Data Science), is my original work.</p>
  <p>The application, data model, sample dataset, analysis code, charts, tests and documentation presented in this report were designed and implemented by me. External libraries used in the project are acknowledged in the References section. This work has not been submitted, in whole or in part, for any other degree, diploma or examination.</p>
  <p>I understand that any breach of academic integrity may result in disciplinary action as per the rules of the institution.</p>
  <div class="signature-block">
    <div>
      <div class="sig-line"></div>
      <div class="sig-label">{STUDENT}</div>
      <div class="sig-sub">Roll No. {ROLL}</div>
      <div class="sig-sub">{COURSE}, Section {SECTION}</div>
    </div>
    <div>
      <div class="sig-line"></div>
      <div class="sig-label">Date</div>
      <div class="sig-sub">{REPORT_DATE}</div>
      <div class="sig-sub">Place: ____________________</div>
    </div>
  </div>
</section>""")

    # ------------------------------------------------------------- certificate
    H.append(f"""
<section class="front">
  {an("ANCHCERT")}
  <div class="front-kicker">Department of Computer Applications</div>
  <h1 class="front-title">Certificate</h1>
  <p>This is to certify that the project work entitled <strong>&ldquo;Python Productivity Management System&rdquo;</strong> has been carried out by <strong>{STUDENT}</strong>, Roll No. <strong>{ROLL}</strong>, a student of <strong>BCA (Artificial Intelligence and Data Science), Section {SECTION}</strong>, during the academic year 2026&ndash;27.</p>
  <p>The work has been completed under my supervision and is a bonafide record of the student&rsquo;s own effort. The project demonstrates the design and implementation of a task management application with CSV storage, productivity analysis using Pandas, visualisation using Matplotlib, automated testing and documentation.</p>
  <p>This report is submitted in partial fulfilment of the requirements for the award of the degree of Bachelor of Computer Applications (Artificial Intelligence and Data Science).</p>
  <div class="signature-block">
    <div>
      <div class="sig-line"></div>
      <div class="sig-label">Project Guide</div>
      <div class="sig-sub">Name: ____________________</div>
      <div class="sig-sub">Designation: ______________</div>
    </div>
    <div>
      <div class="sig-line"></div>
      <div class="sig-label">Head of Department</div>
      <div class="sig-sub">Name: ____________________</div>
      <div class="sig-sub">Date: ____________________</div>
    </div>
  </div>
  <div class="signature-block" style="margin-top:16mm">
    <div>
      <div class="sig-line"></div>
      <div class="sig-label">Internal Examiner</div>
      <div class="sig-sub">Signature and date</div>
    </div>
    <div>
      <div class="sig-line"></div>
      <div class="sig-label">External Examiner</div>
      <div class="sig-sub">Signature and date</div>
    </div>
  </div>
</section>""")

    # --------------------------------------------------------- acknowledgement
    H.append(f"""
<section class="front">
  {an("ANCHACK")}
  <div class="front-kicker">Capstone Project</div>
  <h1 class="front-title">Acknowledgement</h1>
  <p>I would like to express my sincere gratitude to my project guide and the faculty of the Department of Computer Applications for their guidance, feedback and encouragement throughout this capstone project. Their suggestions helped me turn an initial idea into a complete, tested and documented application.</p>
  <p>I am thankful to the institution for providing the academic environment, laboratory access and time needed to complete this work. I also thank my classmates and friends who reviewed the application, tested the menu flows and offered practical suggestions for improving the interface and the analysis.</p>
  <p>Finally, I thank my family for their constant support and patience during the development of this project. I am also grateful to the open-source community behind Python, Pandas and Matplotlib, whose well-documented libraries made the analytical and visual parts of this project possible.</p>
  <div class="signature-block">
    <div>
      <div class="sig-line"></div>
      <div class="sig-label">{STUDENT}</div>
      <div class="sig-sub">Roll No. {ROLL}</div>
    </div>
    <div>
      <div class="sig-line"></div>
      <div class="sig-label">Date</div>
      <div class="sig-sub">{REPORT_DATE}</div>
    </div>
  </div>
</section>""")

    # ---------------------------------------------------------------- contents
    H.append(f"""
<section class="front">
  {an("ANCHTOC")}
  <h1 class="front-title">Table of Contents</h1>
  {toc_rows(pages)}
</section>""")

    # ------------------------------------------------------- list of figures
    H.append(f"""
<section class="front">
  {an("ANCHLOF")}
  <h1 class="front-title">List of Figures and Tables</h1>
  <h2 style="margin-top:2mm">Figures</h2>
  <table class="list-table"><tbody>{list_rows(FIGURES, pages)}</tbody></table>
  <h2>Tables</h2>
  <table class="list-table"><tbody>{list_rows(TABLES, pages)}</tbody></table>
</section>""")

    # ---------------------------------------------------------------- abstract
    H.append(f"""
<section class="front no-break">
  {an("ANCHABS")}
  <div class="front-kicker">Capstone Project Report</div>
  <h1 class="front-title">Abstract</h1>
  <p class="lead">A single Python application that turns simple task records into measurable productivity insight.</p>
  <p>The <strong>Python Productivity Management System</strong> is a menu-driven application for recording tasks, tracking completion and understanding productivity patterns. It was developed as a capstone project to demonstrate the complete lifecycle of a Python data application: requirements, design, implementation, analysis, testing and documentation.</p>
  <p>Tasks are stored in a UTF-8 CSV file and managed through add, view, search, update, complete and delete operations. The system validates dates, categories, priorities, statuses and effort values, and it handles malformed rows and missing files without crashing. Pandas is used to clean the data, derive completion and overdue flags, and calculate metrics such as completion rate, on-time rate, average turnaround, estimated and actual workload, and a weighted productivity score. Matplotlib produces five labelled charts, and a self-contained HTML dashboard combines the metrics, insights, charts and summary tables.</p>
  <p>A deterministic dataset of 40 tasks across six categories and nine weeks is included for reproducibility. On this dataset the application reports 32 completed tasks (80.0%), an on-time rate of 93.8%, eight overdue tasks (20.0%) and a productivity score of 84.8 out of 100. The project includes 39 automated tests, captured console traces, screenshots and this PDF report.</p>
  <p>The result is a reproducible example of how a small Python application can combine file-based storage, data analysis and visual communication to support better personal planning.</p>
  <div class="note"><strong>Keywords:</strong> Python, CSV, Pandas, Matplotlib, task management, productivity analytics, data visualisation, unit testing.</div>
</section>""")

    # ------------------------------------------------------------- chapter 1
    H.append(f"""
<h1 class="chapter">{an("ANCHCH1")}<span class="num">1.</span>Introduction</h1>

<h2>{an("ANCHS11")}1.1 Background</h2>
<p>Personal productivity is the result of many small decisions: what to work on, when to start, and how much time to reserve. When these decisions are made from memory, important work is easily displaced by urgent but less valuable activity. A task list externalises those decisions. A task list that also records dates, effort and outcomes creates a dataset that can be analysed.</p>
<p>Most simple task lists stop at storage. They show what is pending but do not explain why work is late, which categories consume the most effort, or whether completion is improving. The gap between <em>recording</em> work and <em>understanding</em> work is the motivation for this project. The application therefore combines a practical task manager with an analysis layer that produces metrics, charts and written observations.</p>

<h2>{an("ANCHS12")}1.2 Problem Statement</h2>
<p>Tasks are usually scattered across notebooks, chat messages, spreadsheets and memory. This creates four recurring problems: duplication of effort, no single view of upcoming deadlines, no measurement of completion behaviour, and no evidence to support planning. A student may finish many tasks but still be unable to say which category is overloaded or how often deadlines are missed.</p>
<p>The problem addressed by this project is to provide <strong>one integrated application</strong> that records tasks consistently, stores them in an open and inspectable format, applies clear priority rules, and converts the records into useful productivity metrics and visuals.</p>

<h2>{an("ANCHS13")}1.3 Objectives</h2>
<ol>
  <li>Build a single menu-driven Python application for task management.</li>
  <li>Provide complete create, read, update, complete and delete operations.</li>
  <li>Persist records in a human-readable CSV file with backup and safe writes.</li>
  <li>Apply consistent category and priority rules, including manual overrides.</li>
  <li>Validate input and handle expected errors without crashing.</li>
  <li>Analyse productivity with Pandas and generate written insights.</li>
  <li>Produce labelled Matplotlib charts and a self-contained HTML dashboard.</li>
  <li>Verify the application with automated tests and document the evidence.</li>
</ol>

<h2>{an("ANCHS14")}1.4 Scope</h2>
<p>The project is deliberately scoped as a single-user, local-first desktop application. This keeps the system easy to run, inspect and evaluate, while still covering the full data lifecycle from entry to insight.</p>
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
<tr><td>Automated tests and evidence capture</td><td>Production deployment and hosting</td></tr>
</tbody></table>

<h2>{an("ANCHS15")}1.5 Methodology</h2>
<p>The project followed the five phases required by the capstone brief. Each phase produced a concrete deliverable that fed the next phase.</p>
<table>
<caption><span class="tbl-label">Table 1.1:</span> Phase-wise methodology and deliverables</caption>
<thead><tr><th style="width:18%">Phase</th><th>Main activities</th><th style="width:30%">Deliverable</th></tr></thead>
<tbody>
<tr><td><strong>1. Design</strong></td><td>Define the problem, users, data fields, rules, storage format and module boundaries.</td><td>Design document, data dictionary and menu plan.</td></tr>
<tr><td><strong>2. Implementation</strong></td><td>Build the task model, CSV storage, CRUD flows, validation and console interface.</td><td>Working application with sample data.</td></tr>
<tr><td><strong>3. Analysis</strong></td><td>Clean data with Pandas, calculate metrics, generate insights and charts.</td><td>Metrics, five charts and HTML dashboard.</td></tr>
<tr><td><strong>4. Testing</strong></td><td>Write unit tests, exercise boundaries, capture invalid-input evidence.</td><td>39 passing tests and validation traces.</td></tr>
<tr><td><strong>5. Documentation</strong></td><td>Prepare README, screenshots, report, PDF and public repository.</td><td>Submission package and GitHub release.</td></tr>
</tbody></table>

<h2>{an("ANCHS16")}1.6 Organisation of the Report</h2>
<p><strong>Chapter 2</strong> analyses requirements and feasibility. <strong>Chapter 3</strong> presents the system design, data model and storage strategy. <strong>Chapter 4</strong> describes the implementation with code extracts and screenshots. <strong>Chapter 5</strong> presents the analysis results, charts and discussion. <strong>Chapter 6</strong> documents the testing strategy and evidence. <strong>Chapter 7</strong> concludes the report and outlines future work. The appendices provide a user manual, sample records and an evidence index.</p>""")

    # ------------------------------------------------------------- chapter 2
    H.append(f"""
<h1 class="chapter">{an("ANCHCH2")}<span class="num">2.</span>Requirement Analysis</h1>

<h2>{an("ANCHS21")}2.1 Existing Systems and Their Limitations</h2>
<p>Task tracking is not a new problem, and several approaches are already in common use. Each has strengths, but none provides the combination of simple local storage, consistent rules and custom analysis that this project requires.</p>
{table("ANCHT21", "2.1", "Limitations of common task-tracking approaches", ["Approach", "Strengths", "Limitations"], [
    ["Paper notebook", "Fast, portable, no power required", "No search, reminders, backup or analysis"],
    ["Spreadsheet", "Flexible columns and simple formulas", "Manual formulas, weak validation, easy to corrupt"],
    ["Notes application", "Convenient capture and syncing", "Deadlines and completion tracking are informal"],
    ["Dedicated task app", "Rich reminders and mobile access", "Closed data format, limited custom analysis, subscriptions"],
    ["Ad-hoc scripts", "Fully customisable", "Often fragile, undocumented and hard to reproduce"],
], widths=["22%", "34%", "44%"])}
<p>The common gap is the absence of a small, transparent system that treats the task list as a dataset. The proposed application fills that gap without attempting to replace a full commercial task manager.</p>

<h2>{an("ANCHS22")}2.2 Proposed System</h2>
<p>The proposed system is a single-user command-line application with a menu-driven interface. CSV is used as the storage contract between modules, which means the data can be opened in a spreadsheet, inspected in a text editor, or loaded directly into Pandas. The application is organised around four responsibilities: presentation, task management, analysis and storage.</p>
<ul>
  <li><strong>Local and transparent:</strong> all data stays in <code>data/tasks.csv</code>; no account or network connection is required.</li>
  <li><strong>Rule-based:</strong> categories are fixed and priority follows a documented due-date rule, with a manual override.</li>
  <li><strong>Analytical:</strong> Pandas calculates completion, overdue, on-time and workload metrics rather than relying on manual counting.</li>
  <li><strong>Visual:</strong> Matplotlib charts and an HTML dashboard make the results readable at a glance.</li>
  <li><strong>Testable:</strong> the core logic is separated from the menu so it can be tested without interactive input.</li>
</ul>

<div class="keep">
<h2>{an("ANCHS23")}2.3 Functional Requirements</h2>
{table("ANCHT22", "2.2", "Functional requirements", ["ID", "Requirement", "Acceptance condition"], [
    ["FR-01", "Add a task", "A valid task is saved with a unique ID and appears in the list"],
    ["FR-02", "Generate task IDs", "IDs follow the sequence T0001, T0002, ..."],
    ["FR-03", "Validate input", "Invalid values produce a clear message and are not saved"],
    ["FR-04", "Assign automatic priority", "Priority follows the due-date rule"],
    ["FR-05", "Allow manual priority", "A manual choice is stored and preserved"],
    ["FR-06", "View tasks", "Tasks are shown in a sorted, readable table"],
    ["FR-07", "Search and filter", "Keyword, status, category, priority and overdue filters work"],
    ["FR-08", "Update a task", "Selected fields are changed and persisted"],
    ["FR-09", "Mark complete", "Status, completion date and actual minutes are recorded"],
    ["FR-10", "Delete a task", "The task is removed after confirmation"],
    ["FR-11", "Persist to CSV", "Every change survives an application restart"],
    ["FR-12", "Analyse productivity", "Metrics and insights are produced from the CSV data"],
    ["FR-13", "Generate visuals", "Five charts and a dashboard are written to disk"],
    ["FR-14", "Demonstrate and test", "Demo modes and an automated test suite are available"],
], widths=["9%", "31%", "60%"])}
</div>

<div class="keep">
<h2>{an("ANCHS24")}2.4 Non-Functional Requirements</h2>
{table("ANCHT23", "2.3", "Non-functional requirements", ["ID", "Quality", "Requirement"], [
    ["NFR-01", "Usability", "A first-time user can complete the main flows from the numbered menu"],
    ["NFR-02", "Reliability", "A failed write must not leave a partially written CSV file"],
    ["NFR-03", "Data integrity", "Every saved record is validated before it is written"],
    ["NFR-04", "Portability", "The application runs on Windows, macOS and Linux with Python 3.10+"],
    ["NFR-05", "Performance", "Loading and analysing 40 records completes in under two seconds"],
    ["NFR-06", "Maintainability", "Modules have a single responsibility and use type hints"],
    ["NFR-07", "Testability", "Core logic can be tested without the interactive menu"],
    ["NFR-08", "Privacy", "Data remains local; no personal information is transmitted"],
], widths=["10%", "20%", "70%"])}
</div>

<h2>{an("ANCHS25")}2.5 Feasibility Study</h2>
<h3>Technical feasibility</h3>
<p>Python provides everything the project needs: the standard library supplies CSV handling, dates, file operations and unit testing; Pandas supplies data cleaning and aggregation; Matplotlib supplies publication-quality charts. The development machine already had Python 3.14.7, Pandas 3.0.6 and Matplotlib 3.11.2 available, so no new platform was required.</p>
<h3>Economic feasibility</h3>
<p>The project uses open-source software and existing hardware. There are no licence fees, server costs or subscription charges. The only cost is development time, which is part of the academic requirement.</p>
<h3>Operational feasibility</h3>
<p>The interface is a numbered menu with prompts and defaults. No training is required beyond the user manual in Appendix A. Because data is stored in CSV, a user can inspect or back up records with familiar tools.</p>
<h3>Schedule feasibility</h3>
<p>The five phases map to the capstone timeline. Each phase produces a testable increment, and the deterministic sample dataset makes the analysis reproducible during demonstrations.</p>

<h2>{an("ANCHS26")}2.6 Software and Hardware Requirements</h2>
{table("ANCHT24", "2.4", "Software and hardware requirements", ["Component", "Minimum requirement", "Used in this project"], [
    ["Operating system", "Windows 10, macOS 12 or a modern Linux distribution", "Windows 11"],
    ["Python", "3.10 or newer", "3.14.7"],
    ["Pandas", "1.5 or newer", "3.0.6"],
    ["Matplotlib", "3.6 or newer", "3.11.2"],
    ["Memory", "4 GB RAM", "16 GB RAM"],
    ["Disk space", "100 MB free", "Less than 50 MB used"],
    ["Editor and tools", "Any text editor and terminal", "VS Code, Git, GitHub CLI"],
], widths=["22%", "46%", "32%"])}""")

    # ------------------------------------------------------------- chapter 3
    H.append(f"""
<h1 class="chapter">{an("ANCHCH3")}<span class="num">3.</span>System Design</h1>

<h2>{an("ANCHS31")}3.1 System Architecture</h2>
<p>The application uses a layered design. The presentation layer collects input and formats output; the application layer enforces task rules; the analysis layer converts records into metrics; and the storage layer owns all file access. Keeping these responsibilities separate makes the behaviour easier to test and change.</p>
<div class="arch">
  {an("ANCHF31")}
  <div class="arch-layer"><div class="arch-name">Presentation layer</div><div class="arch-files">main.py &middot; cli.py &middot; display.py</div></div>
  <div class="arch-arrow">&#9660;</div>
  <div class="arch-layer alt"><div class="arch-name">Application layer</div><div class="arch-files">task_manager.py &middot; models.py &middot; exceptions.py</div></div>
  <div class="arch-arrow">&#9660;</div>
  <div class="arch-layer"><div class="arch-name">Analysis and reporting layer</div><div class="arch-files">analytics.py &middot; charts.py &middot; reports.py</div></div>
  <div class="arch-arrow">&#9660;</div>
  <div class="arch-layer data"><div class="arch-name">Storage layer</div><div class="arch-files">storage.py &middot; data/tasks.csv &middot; data/sample_tasks.csv</div></div>
</div>
<p class="chart-note">Figure 3.1: Layered architecture. Each layer depends only on the layer below it.</p>
<p>The menu never manipulates CSV rows directly. It calls task-manager methods, which validate the complete task and then ask the storage layer to save the collection. The analyzer reads the same CSV file, so the analysis always reflects the saved state rather than an in-memory copy.</p>

<h2>{an("ANCHS32")}3.2 Module Design</h2>
{table("ANCHT31", "3.1", "Module responsibilities", ["Module", "Responsibility", "Key functions or classes"], [
    ["config.py", "Paths, categories, priorities, statuses and CSV fields", "Constants"],
    ["exceptions.py", "Custom exception hierarchy", "ValidationError, TaskNotFoundError, StorageError, AnalysisError"],
    ["models.py", "Task dataclass, date parsing, validation and priority", "Task, parse_iso_date, auto_priority, validate_task"],
    ["storage.py", "CSV loading, atomic saving, backup and malformed rows", "CSVStorage.load, CSVStorage.save"],
    ["task_manager.py", "CRUD, search, filters and persistence orchestration", "TaskManager.add_task, update_task, mark_completed, delete_task, search"],
    ["analytics.py", "Pandas cleaning, metrics, summaries and insights", "ProductivityAnalyzer.summary, category_summary, priority_summary, weekly_trend"],
    ["charts.py", "Five Matplotlib charts", "ChartGenerator.generate_all"],
    ["reports.py", "Text reports and self-contained HTML dashboard", "write_summary, write_insights, write_dashboard"],
    ["display.py", "Console table formatting", "task_table, summary_table"],
    ["cli.py", "Menu, prompts, flags and demo orchestration", "ProductivityCLI.run"],
    ["demo.py", "Scripted walkthrough and validation evidence", "run_scripted_demo, run_validation_demo"],
    ["sample_data.py", "Deterministic 40-task dataset", "build_sample_rows"],
], widths=["18%", "42%", "40%"])}

<h2>{an("ANCHS33")}3.3 Data Model</h2>
<p>The application uses a single <code>Task</code> entity. Each task has an identifier, descriptive fields, scheduling fields, effort fields and a small set of state fields. The CSV file mirrors the dataclass exactly, which keeps serialisation simple and avoids a separate mapping layer.</p>
{table("ANCHT32", "3.2", "Task data dictionary", ["Field", "Type", "Rule"], [
    ["task_id", "Text", "Unique identifier in the form T0001"],
    ["title", "Text", "Required, 1&ndash;100 characters"],
    ["description", "Text", "Optional, maximum 300 characters"],
    ["category", "Text", "Work, Study, Health, Personal, Finance or Other"],
    ["priority", "Text", "High, Medium or Low"],
    ["priority_mode", "Text", "auto or manual"],
    ["status", "Text", "Pending, In Progress or Completed"],
    ["created_date", "Date", "YYYY-MM-DD; not in the future"],
    ["due_date", "Date", "YYYY-MM-DD; not before the created date"],
    ["completed_date", "Date", "Required when status is Completed"],
    ["estimated_minutes", "Integer", "1&ndash;1440"],
    ["actual_minutes", "Integer", "0&ndash;1440; defaults to the estimate when completed"],
    ["tags", "Text", "Up to 5 semicolon-separated tags"],
], widths=["20%", "12%", "68%"])}
<p>The model is intentionally flat. A single user does not need projects, subtasks or dependencies, and adding those relationships would complicate the CSV format without improving the capstone analysis.</p>

<div class="keep">
<h2>{an("ANCHS34")}3.4 Process Flow</h2>
<p>The main process is a loop: load, act, save, and return to the menu. Analysis is a read-only branch that never modifies task data.</p>
<div class="flow">
  {an("ANCHF32")}
  <div class="flow-step"><span class="flow-num">1</span>Start <code>python main.py</code> and load <code>data/tasks.csv</code></div>
  <div class="flow-arrow">&#9660;</div>
  <div class="flow-step"><span class="flow-num">2</span>Display the main menu and read the user&rsquo;s choice</div>
  <div class="flow-arrow">&#9660;</div>
  <div class="flow-step"><span class="flow-num">3</span>Collect input and validate dates, categories, priorities and effort</div>
  <div class="flow-arrow">&#9660;</div>
  <div class="flow-step"><span class="flow-num">4</span>Apply the change in memory and save the complete collection atomically</div>
  <div class="flow-arrow">&#9660;</div>
  <div class="flow-step"><span class="flow-num">5</span>For analysis, load the CSV into Pandas, calculate metrics and write reports</div>
  <div class="flow-arrow">&#9660;</div>
  <div class="flow-step"><span class="flow-num">6</span>Return to the menu until the user chooses Exit</div>
</div>
<p class="chart-note">Figure 3.2: Task lifecycle and data flow.</p>
</div>

<h2>{an("ANCHS35")}3.5 Priority Assignment Logic</h2>
<p>Priority is derived from the number of days between today and the due date. The rule is simple enough to explain to a user and deterministic enough to test at the boundaries.</p>
{table("ANCHT33", "3.3", "Automatic priority rules", ["Days until due date", "Priority", "Typical situation"], [
    ["2 or fewer (including overdue)", "High", "Due today, tomorrow or already late"],
    ["3 to 7", "Medium", "Due later this week"],
    ["8 or more", "Low", "Planned for a later week"],
], widths=["32%", "18%", "50%"])}
{code('''def auto_priority(due_date: str, reference_date: date | None = None) -> str:
    due = parse_iso_date(due_date, "Due date")
    base = reference_date or date.today()
    days_left = (due - base).days
    if days_left <= 2:
        return "High"
    if days_left <= 7:
        return "Medium"
    return "Low"''')}
<p>A manual priority is stored with <code>priority_mode=manual</code>. When the due date later changes, the manual value is preserved. If the mode is <code>auto</code>, the priority is recalculated whenever the due date changes. This gives the user control without silently overriding an explicit decision.</p>

<h2>{an("ANCHS36")}3.6 Storage Design</h2>
<p>The active file is <code>data/tasks.csv</code>; <code>data/sample_tasks.csv</code> is the committed reference dataset. The format is a single header row followed by one row per task, encoded as UTF-8. CSV was chosen because it is readable, diff-friendly and directly compatible with Pandas.</p>
<p>Writes are atomic. The storage layer first validates every task, copies the previous file to <code>data/tasks_backup.csv</code>, writes the new content to a temporary file, and then replaces the original with <code>os.replace</code>. If the write fails, the temporary file is removed and the previous data remains intact.</p>
{code('''temp_path = self.path.with_name(f"{self.path.name}.tmp")
with temp_path.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
    writer.writeheader()
    for task in tasks:
        writer.writerow(task.to_dict())
os.replace(temp_path, self.path)''')}
<p>On load, each row is converted into a task and validated. A malformed row is skipped with a warning rather than stopping the whole application. This is important for a file that a user may edit by hand: one bad date should not make the remaining records inaccessible.</p>

<h2>{an("ANCHS37")}3.7 Interface Design</h2>
<p>The interface is a numbered menu. Each option maps to one task or one report action, and every prompt has a default where a sensible default exists. The menu is intentionally flat so that a demonstration does not require navigating nested screens.</p>
{table("ANCHT34", "3.4", "Main menu design", ["Option", "Action", "Data written"], [
    ["1", "Add task", "A new row in tasks.csv"],
    ["2", "View or search tasks", "No change"],
    ["3", "Update task", "Updated fields in tasks.csv"],
    ["4", "Mark task complete", "Status, date and actual minutes"],
    ["5", "Delete task", "Row removed after confirmation"],
    ["6", "Productivity analysis and charts", "Charts and report files"],
    ["7", "Validation demonstration", "Temporary data only"],
    ["8", "Run automated tests", "Test output"],
    ["9", "Exit", "No change"],
], widths=["12%", "40%", "48%"])}""")

    # ------------------------------------------------------------- chapter 4
    H.append(f"""
<h1 class="chapter">{an("ANCHCH4")}<span class="num">4.</span>Implementation</h1>

<h2>{an("ANCHS41")}4.1 Technology Stack</h2>
{table("ANCHT41", "4.1", "Technology stack", ["Layer", "Technology", "Why it was selected"], [
    ["Language", "Python 3.14.7", "Readable, widely available and well suited to data work"],
    ["Storage", "CSV and the csv module", "Transparent, portable and directly readable by Pandas"],
    ["Analysis", "Pandas 3.0.6", "Powerful grouping, date handling and aggregation"],
    ["Charts", "Matplotlib 3.11.2", "Reliable static charts with full labelling control"],
    ["Dashboard", "HTML and CSS", "Self-contained output that opens in any browser"],
    ["Testing", "unittest", "Built into Python; no extra test dependency"],
    ["Version control", "Git and GitHub", "History, public hosting and release artefacts"],
], widths=["18%", "26%", "56%"])}

<h2>{an("ANCHS42")}4.2 Project Structure</h2>
<p>The repository is organised by responsibility. The entry point is small; the logic lives in modules that can be imported by the tests.</p>
{code('''python-productivity-capstone/
  main.py                  single entry point
  src/
    config.py              paths and fixed vocabularies
    exceptions.py          custom exceptions
    models.py              Task model and validation
    storage.py             CSV load and atomic save
    task_manager.py        CRUD, search and filters
    analytics.py           Pandas metrics and insights
    charts.py              five Matplotlib charts
    reports.py             text reports and HTML dashboard
    display.py             console tables
    cli.py                 menu and command-line flags
    demo.py                scripted and validation demos
    sample_data.py         deterministic sample generator
  data/                    active and sample CSV files
  charts/                  generated PNG charts
  reports/                 summary, insights and dashboard
  evidence/                captured console traces
  tests/                   39 automated tests
  docs/                    design, report, screenshots and PDF''')}

<h2>{an("ANCHS43")}4.3 Task Management Module</h2>
<p>The main menu is the single entry point for all user actions. It shows the loaded record count and the status split before the user chooses an option.</p>
{figure("ANCHF41", "4.1", "Main menu of the application", "menu.png")}
<p>The task table is sorted by due date and then priority. It shows the identifier, title, category, priority, status, dates and effort so that a user can assess the list without opening individual records.</p>
{figure("ANCHF42", "4.2", "Task list with 40 sample records", "task_table.png", width="96%")}
<p>Adding a task collects a title, description, category, optional manual priority, created date, due date, estimate, tags and status. Pressing Enter accepts the default. The following extract shows the core of the add operation, including the rollback if the save fails.</p>
{code('''def add_task(self, *, title, due_date, description="", category="Other",
             priority="", estimated_minutes=30, tags="", status="Pending",
             completed_date="", actual_minutes=None, created_date=None):
    created = (created_date or today_iso()).strip()
    priority_mode = "manual" if priority else "auto"
    priority_value = priority or auto_priority(due_date)
    task = Task(task_id=self._next_id(), title=title, ..., due_date=due_date)
    validate_task(task)

    previous = list(self.tasks)
    self.tasks.append(task)
    try:
        self.save()
    except Exception:
        self.tasks = previous
        raise
    return task''')}
<p>Updates use <code>dataclasses.replace</code> to create a modified copy, so the original object is not changed until validation succeeds. Completion is a specialised update that sets the status, records today&rsquo;s date and stores the actual minutes; if the user leaves the minutes blank, the estimate is used. Deletion asks for confirmation and restores the previous list if the save fails.</p>
{figure("ANCHF43", "4.3", "Adding a task with automatic priority", "add_task.png", width="92%")}

<h2>{an("ANCHS44")}4.4 Validation and Exception Handling</h2>
<p>Validation is centralised in <code>models.py</code>. The CLI catches expected exceptions and prints a readable message; it does not catch programming errors silently. The custom hierarchy makes the intent of each failure explicit.</p>
<table>
<caption><span class="tbl-label">Table 4.2:</span> Custom exception classes</caption>
<thead><tr><th style="width:26%">Exception</th><th>Raised when</th></tr></thead>
<tbody>
<tr><td><code>ValidationError</code></td><td>A field fails a rule, such as an empty title or an impossible date</td></tr>
<tr><td><code>TaskNotFoundError</code></td><td>An operation refers to a task ID that does not exist</td></tr>
<tr><td><code>StorageError</code></td><td>The CSV file cannot be read or written</td></tr>
<tr><td><code>AnalysisError</code></td><td>The analysis input cannot be loaded or processed</td></tr>
</tbody></table>
{code('''_DATE_RE = re.compile(r"^\\d{4}-\\d{2}-\\d{2}$")

def parse_iso_date(value: str, field_name: str = "Date") -> date:
    cleaned = (value or "").strip()
    if not _DATE_RE.fullmatch(cleaned):
        raise ValidationError(f"{field_name} must use the YYYY-MM-DD format.")
    try:
        return date.fromisoformat(cleaned)
    except ValueError as exc:
        raise ValidationError(
            f"{field_name} is not a valid calendar date: {cleaned}"
        ) from exc''')}
<p>The validation demonstration exercises empty titles, impossible dates, invalid categories, effort boundaries, missing completion dates and missing task IDs. It uses a temporary data file, so the active records are not modified.</p>
{figure("ANCHF44", "4.4", "Validation and exception-handling demonstration", "validation.png")}

<h2>{an("ANCHS45")}4.5 Productivity Analysis with Pandas</h2>
<p>The analyzer loads the CSV with <code>dtype=str</code> so that identifiers keep leading zeros and blank values remain visible. It then converts date columns with <code>pd.to_datetime(..., errors="coerce")</code> and numeric columns with <code>pd.to_numeric</code>. Invalid values become missing values instead of crashing the analysis.</p>
{code('''completed_mask = self.df["status"] == "Completed"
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

completion_rate = _percent(int(completed_mask.sum()), total)
on_time_rate = _percent(int(on_time_mask.sum()), int(completed_mask.sum()))
overdue_rate = _percent(int(overdue_mask.sum()), total)''')}
<p>Boolean masks keep the calculations readable and avoid row-by-row loops. The same masks drive the category and priority summaries, which group the frame and aggregate counts, completion rates and hours. The weekly trend resamples the creation and completion dates by week starting on Monday.</p>
<p>The productivity score combines three signals: 45% completion rate, 35% on-time rate and 20% overdue control. The weights are explicit in the code, so the score can be explained and changed without reverse-engineering a formula.</p>

<h2>{an("ANCHS46")}4.6 Visualisation with Matplotlib</h2>
<p>The chart module uses the non-interactive <code>Agg</code> backend so that charts can be generated without a display. Every chart has a title, axis labels, a legend where needed and a tight layout. The five charts answer five different questions.</p>
{figure("ANCHF45", "4.5", "Weekly task creation and completion trend", "chart_completion_trend.png", width="94%")}
<p>The trend chart compares tasks created with tasks completed in each week. A persistent gap between the two lines indicates that work is arriving faster than it is being finished.</p>
{figure("ANCHF46", "4.6", "Task distribution by category", "chart_category_distribution.png", width="88%")}
<p>The category chart shows where the workload is concentrated. In the sample data the five active categories each contain eight tasks, which makes category comparisons fair.</p>
{figure("ANCHF47", "4.7", "Task status by priority", "chart_priority_status.png", width="88%")}
<p>The stacked status chart shows whether high-priority work is actually being completed. It is more informative than a simple priority count because it separates pending, in-progress and completed work.</p>
{figure("ANCHF48", "4.8", "Completion rate by category", "chart_completion_rate_by_category.png", width="88%")}
<p>The completion-rate chart normalises the category comparison. A category with many tasks can still have a low completion rate, and the chart makes that visible.</p>
{figure("ANCHF49", "4.9", "Estimated versus actual workload", "chart_workload_by_category.png", width="90%")}
<p>The workload chart compares estimated and actual hours. It highlights categories where the plan and the reality diverge, which is useful for improving future estimates.</p>

<h2>{an("ANCHS47")}4.7 Dashboard and Report Generation</h2>
<p>The dashboard is a single HTML file with embedded chart images, summary cards, insights and tables. It can be opened directly from disk and does not require a web server. This makes it suitable for submission and for sharing with a reviewer.</p>
{figure("ANCHF410", "4.10", "Dashboard overview and headline metrics", "dashboard_1.png")}
{figure("ANCHF411", "4.11", "Dashboard visual insights", "dashboard_2.png")}
{figure("ANCHF412", "4.12", "Dashboard summary tables", "dashboard_3.png")}
<p>Two text reports are also written: <code>reports/summary.txt</code> contains the metrics and summary tables, and <code>reports/insights.txt</code> contains the generated observations. The PDF version of this report is produced from a styled HTML source, which keeps the layout consistent and makes regeneration repeatable.</p>""")

    # ------------------------------------------------------------- chapter 5
    H.append(f"""
<h1 class="chapter">{an("ANCHCH5")}<span class="num">5.</span>Results and Discussion</h1>

<h2>{an("ANCHS51")}5.1 Dataset Overview</h2>
<p>The committed dataset contains 40 deterministic sample tasks spread across nine calendar weeks, from 5 October 2026 to 30 November 2026. It includes completed, pending and in-progress work, on-time and late completions, overdue tasks, six categories and three priority levels. The dataset is generated by <code>src/sample_data.py</code>, so the analysis can be reproduced exactly.</p>
{table("ANCHT51", "5.1", "Dataset composition", ["Dimension", "Values", "Notes"], [
    ["Records", "40", "Deterministic sample"],
    ["Categories", "Work, Study, Health, Personal, Finance, Other", "Other is available but unused in this sample"],
    ["Priorities", "High, Medium, Low", "8 high, 16 medium, 16 low"],
    ["Statuses", "Pending, In Progress, Completed", "5 pending, 3 in progress, 32 completed"],
    ["Period", "05 Oct 2026 to 30 Nov 2026", "Nine week-starting buckets"],
    ["Effort", "Estimated and actual minutes", "Used for workload comparisons"],
], widths=["18%", "44%", "38%"])}

<h2>{an("ANCHS52")}5.2 Overall Productivity Metrics</h2>
<div class="kpi-grid">
  <div class="kpi"><div class="label">Total tasks</div><div class="value">40</div><div class="sub">sample records</div></div>
  <div class="kpi"><div class="label">Completed</div><div class="value">32</div><div class="sub">80.0% completion</div></div>
  <div class="kpi"><div class="label">On-time rate</div><div class="value">93.8%</div><div class="sub">30 on time, 2 late</div></div>
  <div class="kpi"><div class="label">Overdue</div><div class="value">8</div><div class="sub">20.0% of all tasks</div></div>
  <div class="kpi"><div class="label">Actual effort</div><div class="value">36.5 h</div><div class="sub">68.4 min average</div></div>
  <div class="kpi"><div class="label">Productivity score</div><div class="value">84.8</div><div class="sub">out of 100</div></div>
</div>
{table("ANCHT52", "5.2", "Overall productivity metrics", ["Metric", "Value", "Interpretation"], [
    ["Total tasks", "40", "Size of the analysed dataset"],
    ["Completed", "32", "Tasks with status Completed"],
    ["Pending", "5", "Not yet started"],
    ["In progress", "3", "Started but not finished"],
    ["Completion rate", "80.0%", "Completed divided by total"],
    ["Overdue tasks", "8", "Past due and not completed"],
    ["Overdue rate", "20.0%", "Overdue divided by total"],
    ["On-time rate", "93.8%", "On-time completions divided by completions"],
    ["Average turnaround", "1.4 days", "Completed date minus created date"],
    ["Average actual minutes", "68.4 min", "Mean effort per completed task"],
    ["Estimated workload", "44.6 h", "Sum of all estimates"],
    ["Actual workload", "36.5 h", "Sum of actual minutes for completed tasks"],
    ["Productivity score", "84.8/100", "Weighted composite"],
], widths=["30%", "16%", "54%"])}

<h2>{an("ANCHS53")}5.3 Category Analysis</h2>
<p>Completion is evenly distributed across the five active categories at 75.0%, except Finance, which reaches 100.0%. The equal task counts make the comparison unusually clean: the differences are behavioural rather than structural.</p>
{table("ANCHT53", "5.3", "Category summary", ["Category", "Total", "Done", "Completion", "On-time", "Overdue", "Est. h", "Actual h", "Avg min"], CATEGORY_ROWS, num_cols=(1, 2, 3, 4, 5, 6, 7, 8), widths=["14%", "8%", "8%", "12%", "11%", "10%", "10%", "10%", "12%"])}
<p>Finance has no overdue tasks and the highest completion rate, but its on-time rate is 87.5%, which means one completion was late. Work, Study, Health and Personal each have two overdue tasks. The backlog is therefore spread across categories rather than concentrated in one area.</p>
{figure("ANCHF51", "5.1", "Productivity analysis console output (part 1)", "analysis_1.png")}
{figure("ANCHF52", "5.2", "Productivity analysis console output (part 2)", "analysis_2.png")}

<h2>{an("ANCHS54")}5.4 Priority Analysis</h2>
<p>All eight high-priority tasks are completed. Medium-priority work is 81.2% complete, with three tasks still in progress. Low-priority work is 68.8% complete and accounts for all five pending tasks. This is consistent with rational prioritisation, but it also shows where a backlog can accumulate.</p>
{table("ANCHT54", "5.4", "Priority summary", ["Priority", "Total", "Pending", "In progress", "Completed", "Completion"], PRIORITY_ROWS, num_cols=(1, 2, 3, 4, 5), widths=["18%", "12%", "14%", "16%", "16%", "24%"])}
<p>The result is a useful distinction between <em>urgent</em> and <em>important</em> work. High-priority tasks are under control; the risk sits in low-priority tasks that are repeatedly deferred. A reviewer should not read the 80.0% overall completion rate as uniform performance across priority levels.</p>

<h2>{an("ANCHS55")}5.5 Weekly Trend Analysis</h2>
<p>Task creation is fairly steady at four to five tasks per week, with a drop to two in the final partial week. Completion follows a similar pattern but peaks at five in the week starting 23 November 2026.</p>
{table("ANCHT55", "5.5", "Weekly creation and completion trend", ["Week starting", "Created", "Completed"], WEEK_ROWS, num_cols=(1, 2), widths=["40%", "30%", "30%"])}
<p>The gap between creation and completion is small in most weeks, which explains the high on-time rate. The final week is incomplete because the dataset ends on 30 November; the lower creation count should not be interpreted as a decline in activity.</p>

<h2>{an("ANCHS56")}5.6 Workload Analysis</h2>
<p>The estimated workload is 44.6 hours and the actual workload for completed tasks is 36.5 hours. The difference is partly explained by unfinished work and partly by tasks finishing faster than planned. Finance is the only category where actual hours exceed the estimate (9.4 versus 8.9), which suggests that financial tasks were underestimated.</p>
<p>Workload should be read alongside completion. A category with high estimated hours and low completion may indicate over-commitment rather than low effort. The dashboard presents both so that the reader can make that judgement.</p>

<h2>{an("ANCHS57")}5.7 Productivity Score</h2>
<p>The score is a transparent weighted composite rather than a learned metric. It rewards completion, rewards on-time delivery and penalises overdue work.</p>
{code('''score = 0.45 * completion_rate
      + 0.35 * on_time_rate
      + 0.20 * max(0, 100 - overdue_rate)''')}
<p>For the sample data: <strong>0.45 &times; 80.0 + 0.35 &times; 93.8 + 0.20 &times; 80.0 = 36.0 + 32.8 + 16.0 = 84.8</strong>. The score is useful as a single summary, but it should not replace the detailed metrics. A high completion rate can hide late work, and a high on-time rate can hide a small number of completed tasks.</p>

<h2>{an("ANCHS58")}5.8 Discussion and Recommendations</h2>
<p>The sample results describe a productive period with a clear weak point: overdue work remains at 20% even though on-time performance among completed tasks is strong. The pattern suggests that most tasks are finished on time once started, but a minority are allowed to drift past their due dates. The five pending low-priority tasks are the most likely source of future overdue work.</p>
<ul>
  <li><strong>Review low-priority backlog weekly.</strong> A short weekly review would prevent deferred tasks from becoming invisible.</li>
  <li><strong>Split large tasks.</strong> Tasks with estimates above two hours are more likely to be postponed; smaller units are easier to start.</li>
  <li><strong>Use the due-soon filter.</strong> The seven-day window turns the task list into an actionable shortlist.</li>
  <li><strong>Compare estimates with actuals.</strong> The workload chart can improve future planning, especially for Finance tasks.</li>
  <li><strong>Treat the score as a trend, not a target.</strong> The component metrics explain more than the composite alone.</li>
</ul>""")

    # ------------------------------------------------------------- chapter 6
    H.append(f"""
<h1 class="chapter">{an("ANCHCH6")}<span class="num">6.</span>Testing and Validation</h1>

<h2>{an("ANCHS61")}6.1 Testing Strategy</h2>
<p>Testing combines automated unit tests with manual functional and boundary checks. The automated suite uses Python&rsquo;s built-in <code>unittest</code> framework and temporary directories, so tests do not modify the active data file. The manual checks cover the interactive menu, which is difficult to assert automatically without a terminal driver.</p>
<ul>
  <li><strong>Unit tests</strong> for models, storage, task management, analytics, charts and reports.</li>
  <li><strong>Integration checks</strong> for the save-load round trip and the analysis pipeline.</li>
  <li><strong>Boundary tests</strong> for minutes, priority thresholds, dates and tag limits.</li>
  <li><strong>Negative tests</strong> for invalid input and missing records.</li>
  <li><strong>Regression checks</strong> after refactoring and before submission.</li>
</ul>

<h2>{an("ANCHS62")}6.2 Test Environment</h2>
<table>
<caption><span class="tbl-label">Table 6.1:</span> Test environment</caption>
<thead><tr><th style="width:30%">Item</th><th>Value</th></tr></thead>
<tbody>
<tr><td>Operating system</td><td>Windows 11</td></tr>
<tr><td>Python</td><td>3.14.7</td></tr>
<tr><td>Pandas</td><td>3.0.6</td></tr>
<tr><td>Matplotlib</td><td>3.11.2</td></tr>
<tr><td>Test framework</td><td>unittest</td></tr>
<tr><td>Test command</td><td><code>python -m unittest discover -s tests -v</code></td></tr>
</tbody></table>

<h2>{an("ANCHS63")}6.3 Automated Test Results</h2>
<p>The suite contains <strong>39 tests</strong> and completes in approximately three seconds. All tests pass.</p>
{figure("ANCHF61", "6.1", "Automated test results", "tests.png")}
{table("ANCHT61", "6.1", "Automated test coverage by module", ["Test module", "Focus", "Result"], [
    ["test_task_manager.py", "CRUD, validation, priority, search, completion, persistence", "Pass"],
    ["test_storage.py", "Missing files, round trip, malformed rows, backups", "Pass"],
    ["test_analytics.py", "Metrics, summaries, trends, empty data, charts, reports", "Pass"],
], widths=["28%", "58%", "14%"])}

<h2>{an("ANCHS64")}6.4 Functional Test Cases</h2>
<p>The following cases were exercised through the application and the test suite. They cover the main user journeys and the most important state transitions.</p>
{table("ANCHT62", "6.2", "Selected functional test cases", ["ID", "Scenario", "Expected result", "Status"], [
    ["TC-01", "Add a valid task", "Task saved with a new ID", "Pass"],
    ["TC-02", "Add two tasks", "IDs increment in sequence", "Pass"],
    ["TC-03", "Due today", "Priority is High", "Pass"],
    ["TC-05", "Due in three days", "Priority is Medium", "Pass"],
    ["TC-07", "Due in eight days", "Priority is Low", "Pass"],
    ["TC-08", "Change the due date of a manual task", "Manual priority is preserved", "Pass"],
    ["TC-09", "Change the due date of an automatic task", "Priority is recalculated", "Pass"],
    ["TC-13", "Mark a task complete with 25 minutes", "Status, date and actual minutes saved", "Pass"],
    ["TC-14", "Mark complete with blank minutes", "Actual minutes default to the estimate", "Pass"],
    ["TC-16", "Search for a keyword", "Only matching tasks are returned", "Pass"],
    ["TC-21", "Filter overdue tasks", "Only past-due incomplete tasks are returned", "Pass"],
    ["TC-23", "Save, restart and load", "Records and values are unchanged", "Pass"],
], widths=["10%", "38%", "40%", "12%"])}

<h2>{an("ANCHS65")}6.5 Boundary and Invalid-Input Tests</h2>
<p>Boundary tests are important because the priority and effort rules use thresholds. The suite checks both sides of each threshold, not only a typical value.</p>
{table("ANCHT63", "6.3", "Boundary and invalid-input tests", ["ID", "Input", "Expected result", "Status"], [
    ["BV-01", "Empty title", "ValidationError", "Pass"],
    ["BV-02", "Title over 100 characters", "ValidationError", "Pass"],
    ["BV-03", "Date 2026-02-30", "ValidationError", "Pass"],
    ["BV-04", "Date 02/12/2026", "ValidationError", "Pass"],
    ["BV-05", "Due date before created date", "ValidationError", "Pass"],
    ["BV-06", "Created date in the future", "ValidationError", "Pass"],
    ["BV-07", "Completed without a completion date", "ValidationError", "Pass"],
    ["BV-10", "Category Unknown", "ValidationError", "Pass"],
    ["BV-12", "Estimated minutes 0", "ValidationError", "Pass"],
    ["BV-13", "Estimated minutes 1", "Accepted", "Pass"],
    ["BV-14", "Estimated minutes 1440", "Accepted", "Pass"],
    ["BV-15", "Estimated minutes 1441", "ValidationError", "Pass"],
    ["BV-18", "Six tags", "ValidationError", "Pass"],
    ["BV-20", "Update missing task T9999", "TaskNotFoundError", "Pass"],
    ["BV-22", "Malformed CSV row", "Row skipped, valid rows loaded", "Pass"],
    ["BV-24", "Analyse an empty dataset", "Zero metrics, no crash", "Pass"],
], widths=["10%", "40%", "36%", "14%"])}

<h2>{an("ANCHS66")}6.6 Exception-Handling Demonstration</h2>
<p>The validation demo prints each handled case next to the message the user would see. It uses a temporary file so that the demonstration is safe to repeat.</p>
{table("ANCHT64", "6.4", "Exception-handling demonstration", ["Case", "Handled message"], [
    ["Empty title", "Title cannot be empty."],
    ["Invalid date", "Due date is not a valid calendar date: 2026-02-30"],
    ["Invalid category", "Category must be one of: Work, Study, Health, Personal, Finance, Other."],
    ["Estimate below 1", "Estimated minutes must be between 1 and 1440."],
    ["Estimate above 1440", "Estimated minutes must be between 1 and 1440."],
    ["Completed without date", "Completed tasks require a completed date."],
    ["Missing task update", "Task 'T9999' was not found."],
    ["Corrupted CSV row", "Row 3 skipped: Created date must use the YYYY-MM-DD format."],
], widths=["30%", "70%"])}

<h2>{an("ANCHS67")}6.7 Reliability Measures</h2>
<ul>
  <li>Atomic CSV writes using a temporary file and <code>os.replace</code>.</li>
  <li>Backup of the previous file before an overwrite.</li>
  <li>Validation of every record before saving.</li>
  <li>Malformed rows skipped with a warning instead of aborting the load.</li>
  <li>Custom exceptions for expected failures and friendly CLI messages.</li>
  <li>File logging in <code>logs/app.log</code> for later inspection.</li>
  <li>Empty-data handling in analysis, charts and reports.</li>
  <li>Test isolation using temporary directories.</li>
  <li>Confirmation before deletion.</li>
</ul>
<p class="small">The main limitation of the test strategy is that the interactive menu is verified manually. A future version could add scripted terminal tests using a pseudo-terminal or a library such as <code>pexpect</code>.</p>""")

    # ------------------------------------------------------------- chapter 7
    H.append(f"""
<h1 class="chapter">{an("ANCHCH7")}<span class="num">7.</span>Conclusion and Future Scope</h1>

<h2>{an("ANCHS71")}7.1 Summary of Work</h2>
<p>This project delivered a single Python application that manages tasks, stores them in CSV, validates input, analyses productivity with Pandas and presents the results with Matplotlib and an HTML dashboard. It covers the full capstone lifecycle: design, implementation, analysis, testing and documentation. The application is reproducible from a clean clone, and the deterministic sample data makes the reported results repeatable.</p>

<h2>{an("ANCHS72")}7.2 Objectives Achieved</h2>
{table("ANCHT56", "5.6", "Objectives and outcomes", ["Objective", "Outcome", "Status"], [
    ["Single integrated application", "Menu-driven CLI with one entry point", "Achieved"],
    ["Complete task operations", "Add, view, search, update, complete and delete", "Achieved"],
    ["CSV persistence", "Active and sample CSV files with backup", "Achieved"],
    ["Consistent rules", "Fixed categories and documented priority logic", "Achieved"],
    ["Validation and exceptions", "Custom exceptions and validation demo", "Achieved"],
    ["Pandas analysis", "Metrics, summaries, trends and insights", "Achieved"],
    ["Visual output", "Five charts and an HTML dashboard", "Achieved"],
    ["Testing and documentation", "39 tests, evidence traces, screenshots and PDF", "Achieved"],
], widths=["32%", "54%", "14%"])}

<h2>{an("ANCHS73")}7.3 Learning Outcomes</h2>
<ul>
  <li>Designing a small application around clear module boundaries.</li>
  <li>Using dataclasses and custom exceptions to keep validation explicit.</li>
  <li>Writing CSV files safely with backups and atomic replacement.</li>
  <li>Cleaning and aggregating tabular data with Pandas.</li>
  <li>Producing labelled, readable charts with Matplotlib.</li>
  <li>Testing normal, boundary and invalid inputs with <code>unittest</code>.</li>
  <li>Documenting a project for a non-technical reader and a reviewer.</li>
</ul>

<h2>{an("ANCHS74")}7.4 Future Scope</h2>
{table("ANCHT71", "7.1", "Future enhancements", ["Enhancement", "Benefit"], [
    ["Graphical interface", "Easier data entry and a wider audience"],
    ["Web dashboard with filters", "Interactive exploration without regenerating charts"],
    ["Recurring tasks and reminders", "Better support for routine work"],
    ["JSON import and export", "Interoperability with other tools"],
    ["Calendar integration", "Two-way synchronisation with existing schedules"],
    ["Habit and contribution heatmaps", "Longer-term behaviour tracking"],
    ["Multi-user accounts", "Shared team task lists with permissions"],
    ["Forecasting", "Estimate completion dates from historical throughput"],
], widths=["34%", "66%"])}

<h2>7.5 Conclusion</h2>
<p>The Python Productivity Management System meets the capstone requirements in one integrated application. It manages tasks, stores records in CSV, validates input, handles expected errors, analyses productivity with Pandas and generates labelled visual insights with Matplotlib. On the sample dataset it reports an 80.0% completion rate, a 93.8% on-time rate and a productivity score of 84.8 out of 100. The project includes automated tests, sample records, screenshots, charts, output traces and documentation, making the results reproducible and easy to demonstrate.</p>""")

    # ------------------------------------------------------------- references
    H.append(f"""
<h1 class="chapter">{an("ANCHREF")}References</h1>
<ol class="refs">
  <li>Python Software Foundation. <em>The Python Tutorial</em>. Available at: https://docs.python.org/3/tutorial/</li>
  <li>Python Software Foundation. <em>unittest &mdash; Unit testing framework</em>. Available at: https://docs.python.org/3/library/unittest.html</li>
  <li>Python Software Foundation. <em>csv &mdash; CSV file reading and writing</em>. Available at: https://docs.python.org/3/library/csv.html</li>
  <li>The Pandas Development Team. <em>Pandas documentation</em>. Available at: https://pandas.pydata.org/docs/</li>
  <li>The Matplotlib Development Team. <em>Matplotlib documentation</em>. Available at: https://matplotlib.org/stable/</li>
  <li>Python Software Foundation. <em>PEP 8 &mdash; Style Guide for Python Code</em>. Available at: https://peps.python.org/pep-0008/</li>
  <li>Internet Engineering Task Force. <em>RFC 4180: Common Format and MIME Type for CSV Files</em>. 2005.</li>
  <li>Pressman, R. S. and Maxim, B. R. <em>Software Engineering: A Practitioner&rsquo;s Approach</em>. 9th ed. McGraw-Hill, 2020.</li>
  <li>McKinsey Global Institute. <em>The social economy: Unlocking value and productivity through social technologies</em>. 2012. (Background reading on productivity measurement.)</li>
  <li>Somendra Mishra. <em>python-productivity-capstone</em>. GitHub repository. Available at: {REPO}</li>
</ol>
<p class="small">All web references were accessed in November and December 2026. Library versions used in the reported run are listed in Chapter 4 and in <code>requirements.txt</code>.</p>""")

    # ------------------------------------------------------------- appendix A
    H.append(f"""
<h1 class="chapter">{an("ANCHAPPA")}Appendix A: User Manual</h1>

<h2>A.1 Installation</h2>
{code('''git clone https://github.com/Somendra-Mishra/python-productivity-capstone.git
cd python-productivity-capstone

python -m venv .venv
.venv\\Scripts\\activate        # Windows
# source .venv/bin/activate    # macOS / Linux

pip install -r requirements.txt
python main.py --seed
python main.py''')}
<p>The application requires Python 3.10 or newer. The <code>--seed</code> flag writes 40 deterministic sample records to <code>data/tasks.csv</code>. Running <code>python main.py</code> without a flag opens the interactive menu.</p>

<h2>A.2 Command-Line Modes</h2>
<table>
<caption><span class="tbl-label">Table A.1:</span> Available command-line modes</caption>
<thead><tr><th style="width:34%">Command</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td><code>python main.py</code></td><td>Open the interactive menu</td></tr>
<tr><td><code>python main.py --seed</code></td><td>Reset active data with 40 sample records</td></tr>
<tr><td><code>python main.py --analyze</code></td><td>Generate metrics, charts and reports</td></tr>
<tr><td><code>python main.py --demo</code></td><td>Run the scripted walkthrough</td></tr>
<tr><td><code>python main.py --validate-demo</code></td><td>Run the validation demonstration</td></tr>
<tr><td><code>python main.py --test</code></td><td>Run the automated test suite</td></tr>
</tbody></table>

<h2>A.3 Menu Walkthrough</h2>
<p><strong>Add a task.</strong> Choose option 1. Enter a title, an optional description, a category number, an optional priority number, and the dates in <code>YYYY-MM-DD</code> format. Press Enter to accept defaults. The application prints the assigned ID and priority.</p>
<p><strong>View or search.</strong> Choose option 2 to see all tasks, or enter a keyword and optional filters. The table is sorted by due date and priority.</p>
<p><strong>Update a task.</strong> Choose option 3, enter the task ID, then select the field to change. Only the selected field is modified.</p>
<p><strong>Complete a task.</strong> Choose option 4, enter the task ID and the actual minutes. Leave the minutes blank to use the estimate.</p>
<p><strong>Delete a task.</strong> Choose option 5, enter the task ID and confirm. The task is removed from the CSV file.</p>
<p><strong>Analyse.</strong> Choose option 6 to calculate metrics, write the five charts, and regenerate the summary, insights and dashboard files.</p>

<h2>A.4 Troubleshooting</h2>
<table>
<caption><span class="tbl-label">Table A.2:</span> Common problems and solutions</caption>
<thead><tr><th style="width:34%">Symptom</th><th>Solution</th></tr></thead>
<tbody>
<tr><td><code>ModuleNotFoundError: pandas</code></td><td>Activate the virtual environment and run <code>pip install -r requirements.txt</code>.</td></tr>
<tr><td>Charts are not created</td><td>Check that the <code>charts/</code> directory is writable and that Matplotlib is installed.</td></tr>
<tr><td>CSV row skipped on load</td><td>Open the file and check the date format and numeric fields for that row.</td></tr>
<tr><td>Permission denied on save</td><td>Close the CSV file in other programs and check folder permissions.</td></tr>
<tr><td>Unexpected menu input</td><td>Enter the number of the menu option, without extra text.</td></tr>
</tbody></table>""")

    # ------------------------------------------------------------- appendix B
    H.append(f"""
<h1 class="chapter">{an("ANCHAPPB")}Appendix B: Sample Data</h1>
<p>The first eight records of <code>data/sample_tasks.csv</code> are shown below. The complete file contains 40 records and is committed to the repository so that the analysis can be reproduced.</p>
{table("ANCHTB1", "B.1", "Sample task records", ["ID", "Title", "Category", "Priority", "Status", "Due", "Est.", "Actual"], [
    ["T0001", "Prepare capstone proposal", "Work", "High", "Completed", "2026-10-09", "30", "15"],
    ["T0002", "Revise Python functions", "Study", "Medium", "Completed", "2026-10-12", "45", "40"],
    ["T0003", "Morning walk", "Health", "Low", "Completed", "2026-10-10", "30", "30"],
    ["T0004", "Pay electricity bill", "Finance", "High", "Completed", "2026-10-11", "15", "10"],
    ["T0005", "Organise study desk", "Personal", "Low", "Completed", "2026-10-13", "25", "20"],
    ["T0006", "Read Pandas chapter", "Study", "Medium", "Completed", "2026-10-16", "60", "55"],
    ["T0007", "Update project notes", "Work", "Medium", "Completed", "2026-10-17", "20", "18"],
    ["T0008", "Book dental check-up", "Health", "Low", "Pending", "2026-10-20", "10", ""],
], widths=["9%", "30%", "13%", "10%", "13%", "12%", "7%", "6%"])}
<p class="small">The displayed rows are illustrative; the committed CSV is the authoritative dataset. Blank actual minutes indicate a task that has not been completed.</p>""")

    # ------------------------------------------------------------- appendix C
    H.append(f"""
<h1 class="chapter">{an("ANCHAPPC")}Appendix C: Evidence Index</h1>
<p>The repository contains the source code, sample data, generated charts, report files, screenshots and captured console traces. The table below maps each deliverable to its location.</p>
{table("ANCHTC1", "C.1", "Evidence and deliverable index", ["Deliverable", "Location", "Purpose"], [
    ["Application source", "main.py, src/", "Complete implementation"],
    ["Sample data", "data/sample_tasks.csv", "Reproducible 40-record dataset"],
    ["Active data", "data/tasks.csv", "Current working records"],
    ["Charts", "charts/", "Five labelled PNG charts"],
    ["Analysis summary", "reports/summary.txt", "Metrics and summary tables"],
    ["Insights", "reports/insights.txt", "Generated observations"],
    ["Dashboard", "reports/dashboard.html", "Self-contained visual report"],
    ["Screenshots", "docs/screenshots/", "Menu, table, add, analysis, validation, tests, dashboard"],
    ["Console traces", "evidence/", "Captured demo and test output"],
    ["Design document", "docs/PLAN.md", "Phase 1 design"],
    ["Test matrix", "docs/TEST_CASES.md", "Functional and boundary cases"],
    ["Final report", "docs/REPORT.md and this PDF", "Phase 5 report"],
    ["Automated tests", "tests/", "39 unit tests"],
    ["Public repository", REPO, "Source, history and release"],
], widths=["24%", "38%", "38%"])}
<div class="note"><strong>Reproducibility.</strong> From a clean clone, run <code>python main.py --seed</code> and then <code>python main.py --analyze</code>. The same 40 records, metrics and charts are produced. Run <code>python main.py --test</code> to confirm the 39 tests.</div>
<p class="center small" style="margin-top:12mm">End of report</p>""")

    H.append("</body></html>")
    return "\n".join(H)


# ---------------------------------------------------------------------------
# PDF pipeline
# ---------------------------------------------------------------------------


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


def roman(number: int) -> str:
    values = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    result = ""
    for value, symbol in values:
        while number >= value:
            result += symbol
            number -= value
    return result


def resolve_pages(pdf_path: Path) -> tuple[dict[str, str], int]:
    document = pymupdf.open(pdf_path)
    found: dict[str, int] = {}
    for key, _title, _ in [(k, t, None) for _l, t, k in TOC]:
        for index, page in enumerate(document):
            if page.search_for(key):
                found[key] = index
                break
    for key, _number, _caption in FIGURES + TABLES:
        for index, page in enumerate(document):
            if page.search_for(key):
                found[key] = index
                break

    ch1 = found.get("ANCHCH1", 8)
    labels: dict[str, str] = {}
    for key, index in found.items():
        if index < ch1:
            labels[key] = roman(index) if index >= 1 else "—"
        else:
            labels[key] = str(index - ch1 + 1)
    return labels, ch1


def stamp_pdf(source: Path, destination: Path, ch1: int) -> None:
    document = pymupdf.open(source)
    total = len(document)
    for index, page in enumerate(document):
        if index == 0:
            continue
        width = page.rect.width
        left = 51
        right = width - 51
        y_line = page.rect.height - 34
        y_text = page.rect.height - 21

        page.draw_line(
            pymupdf.Point(left, y_line),
            pymupdf.Point(right, y_line),
            color=(0.78, 0.83, 0.88),
            width=0.6,
        )
        label = roman(index) if index < ch1 else str(index - ch1 + 1)
        left_text = f"{STUDENT}  |  {ROLL}"
        center_text = "Python Productivity Management System"
        right_text = f"Page {label}"

        page.insert_text(
            (left, y_text), left_text, fontsize=7.2, fontname="helv",
            color=(0.38, 0.43, 0.49),
        )
        center_width = pymupdf.get_text_length(center_text, fontname="helv", fontsize=7.2)
        page.insert_text(
            ((width - center_width) / 2, y_text), center_text,
            fontsize=7.2, fontname="helv", color=(0.38, 0.43, 0.49),
        )
        right_width = pymupdf.get_text_length(right_text, fontname="helv", fontsize=7.2)
        page.insert_text(
            (right - right_width, y_text), right_text,
            fontsize=7.2, fontname="helv", color=(0.38, 0.43, 0.49),
        )

    document.set_metadata(
        {
            "title": "Python Productivity Management System — Capstone Report",
            "author": STUDENT,
            "subject": "Capstone project report: task management, Pandas analysis and Matplotlib visualisation",
            "keywords": "Python, Pandas, Matplotlib, CSV, task management, productivity",
            "creator": "Python Productivity Management System",
        }
    )
    document.save(destination, garbage=4, deflate=True)
    document.close()
    print(f"[OK] pages={total} size={destination.stat().st_size/1024/1024:.2f} MB")
    print(f"[OK] {destination}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prepare_assets()

    temp_dir = Path(tempfile.gettempdir()) / "opencode" / "capstone_report"
    temp_dir.mkdir(parents=True, exist_ok=True)
    pass1 = temp_dir / "pass1.pdf"
    pass2 = temp_dir / "pass2.pdf"

    print("[1/4] Building first pass...")
    print_pdf(build_html({}), pass1)
    labels, ch1 = resolve_pages(pass1)
    print(f"[2/4] Resolved {len(labels)} anchors; chapter 1 starts at PDF page {ch1 + 1}.")

    print("[3/4] Building final pass...")
    print_pdf(build_html(labels), pass2)

    print("[4/4] Stamping footers and page numbers...")
    stamp_pdf(pass2, OUT_PDF, ch1)

    # Keep a copy in the repository documentation folder.
    shutil.copy2(OUT_PDF, DOCS / "Capstone_Report.pdf")
    print(f"[OK] Repository copy: {DOCS / 'Capstone_Report.pdf'}")


if __name__ == "__main__":
    main()
