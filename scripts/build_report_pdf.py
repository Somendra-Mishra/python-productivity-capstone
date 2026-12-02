"""Convert docs/REPORT.md to a styled HTML report and print it to PDF."""

from __future__ import annotations

import subprocess
from pathlib import Path

import markdown

from src.config import DOCS_DIR, STUDENT_COURSE, STUDENT_NAME, STUDENT_ROLL, STUDENT_SECTION

REPORT_MD = DOCS_DIR / "REPORT.md"
REPORT_HTML = DOCS_DIR / "Capstone_Report.html"
REPORT_PDF = DOCS_DIR / "Capstone_Report.pdf"

CSS = """
@page { size: A4; margin: 15mm 14mm 16mm; }
* { box-sizing: border-box; }
body {
  margin: 0;
  color: #17212b;
  font-family: "Segoe UI", Arial, sans-serif;
  font-size: 11.2px;
  line-height: 1.55;
}
.cover {
  min-height: 250mm;
  display: flex;
  flex-direction: column;
  justify-content: center;
  border-top: 9px solid #245b8f;
  border-bottom: 9px solid #2e7d4f;
  padding: 26mm 20mm;
  margin-bottom: 12mm;
  page-break-after: always;
}
.cover .eyebrow { color: #2e7d4f; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; font-size: 11px; }
.cover h1 { font-size: 34px; line-height: 1.1; color: #123b5d; margin: 10px 0 12px; border: 0; }
.cover .subtitle { font-size: 17px; color: #44566a; margin-bottom: 28px; }
.cover .details { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 26px; max-width: 520px; font-size: 13px; }
.cover .details strong { color: #123b5d; }
.cover .note { margin-top: 30px; color: #5c6b7a; font-size: 12px; }
h1 { font-size: 24px; color: #123b5d; border-bottom: 2px solid #245b8f; padding-bottom: 6px; }
h2 { font-size: 17px; color: #245b8f; margin-top: 24px; page-break-after: avoid; }
h3 { font-size: 13.5px; color: #2e7d4f; page-break-after: avoid; }
p { margin: 6px 0 8px; }
ul, ol { margin: 6px 0 10px 20px; padding: 0; }
li { margin: 3px 0; }
table { width: 100%; border-collapse: collapse; margin: 10px 0 14px; page-break-inside: avoid; font-size: 10.3px; }
th, td { border: 1px solid #d7e0e8; padding: 5px 6px; text-align: left; vertical-align: top; }
th { background: #eaf1f7; color: #123b5d; }
tr:nth-child(even) td { background: #fafcfd; }
img { max-width: 100%; max-height: 185mm; display: block; margin: 10px auto 4px; border: 1px solid #d7e0e8; }
em { color: #5c6b7a; }
code { background: #f1f5f8; padding: 1px 4px; border-radius: 3px; font-family: Consolas, monospace; }
pre { background: #f1f5f8; border: 1px solid #d7e0e8; padding: 9px 11px; border-radius: 5px; overflow-x: auto; page-break-inside: avoid; }
pre code { background: transparent; padding: 0; }
blockquote { border-left: 4px solid #2e7d4f; margin: 8px 0; padding: 4px 12px; color: #44566a; background: #f7fbf8; }
a { color: #245b8f; }
hr { border: 0; border-top: 1px solid #d7e0e8; margin: 16px 0; }
"""


def build_html() -> str:
    body = markdown.markdown(
        REPORT_MD.read_text(encoding="utf-8"),
        extensions=["tables", "fenced_code", "sane_lists"],
    )
    cover = f"""
    <div class="cover">
      <div class="eyebrow">Python Capstone Project</div>
      <h1>Python Productivity Management System</h1>
      <div class="subtitle">Task Management, Productivity Analysis and Visual Insights</div>
      <div class="details">
        <div><strong>Student</strong><br>{STUDENT_NAME}</div>
        <div><strong>Roll No.</strong><br>{STUDENT_ROLL}</div>
        <div><strong>Course</strong><br>{STUDENT_COURSE}</div>
        <div><strong>Section</strong><br>{STUDENT_SECTION}</div>
      </div>
      <div class="note">Final report for the 100-mark Python capstone project. Includes design, implementation, analysis, testing, screenshots and evidence references.</div>
    </div>
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Capstone Report — {STUDENT_NAME}</title>
  <style>{CSS}</style>
</head>
<body>
{cover}
{body}
</body>
</html>
"""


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


def main() -> None:
    REPORT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"[OK] HTML report: {REPORT_HTML}")

    chrome = find_chrome()
    if chrome is None:
        print("[WARN] Chrome/Edge not found. HTML report was created, but PDF was not generated.")
        return

    file_url = REPORT_HTML.resolve().as_uri()
    command = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--allow-file-access-from-files",
        "--virtual-time-budget=8000",
        f"--print-to-pdf={REPORT_PDF}",
        file_url,
    ]
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if REPORT_PDF.exists():
        print(f"[OK] PDF report: {REPORT_PDF}")
    else:
        print("[WARN] PDF was not created.")
        if result.stderr:
            print(result.stderr[-1000:])


if __name__ == "__main__":
    main()
