"""Build styled HTML pages from captured CLI output for screenshot evidence."""

from __future__ import annotations

import html
from pathlib import Path

from src.config import (
    APP_NAME,
    DOCS_DIR,
    EVIDENCE_DIR,
    STUDENT_COURSE,
    STUDENT_NAME,
    STUDENT_ROLL,
    STUDENT_SECTION,
)

OUTPUT_DIR = DOCS_DIR / "evidence_html"

def first_lines(text: str, count: int = 18) -> str:
    return "\n".join(text.splitlines()[:count]).rstrip()


def task_table_section(text: str) -> str:
    lines = text.splitlines()
    start = next(
        (index for index, line in enumerate(lines) if line.strip() == "--- View / Search Tasks ---"),
        0,
    )
    end = next(
        (index for index, line in enumerate(lines) if "task(s) shown." in line),
        len(lines) - 1,
    )
    return "\n".join(lines[start : end + 1]).rstrip()


PAGES = {
    "main_menu.html": ("Main menu", "menu_output.txt", first_lines),
    "task_table.html": ("Task table and search output", "menu_output.txt", task_table_section),
    "add_task.html": ("Add task workflow", "add_task_output.txt", None),
    "analysis_summary.html": ("Productivity analysis output", "analysis_output.txt", None),
    "validation_demo.html": ("Validation and exception handling", "validation_output.txt", None),
    "test_results.html": ("Automated test results", "test_output.txt", None),
    "scripted_demo.html": ("Complete scripted walkthrough", "demo_output.txt", None),
}

CSS = """
:root {
  --bg: #0b1220;
  --panel: #111b2e;
  --panel-2: #0d1626;
  --ink: #d8e6f5;
  --muted: #8fa6bf;
  --line: #22334a;
  --green: #7bd88f;
  --blue: #7cc4ff;
  --amber: #f3c969;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 34px;
  background: radial-gradient(circle at top left, #172743, var(--bg) 55%);
  color: var(--ink);
  font-family: "Segoe UI", Arial, sans-serif;
}
.wrap { max-width: 1500px; margin: 0 auto; }
header { margin-bottom: 18px; }
header h1 { margin: 0 0 6px; font-size: 27px; }
header p { margin: 2px 0; color: var(--muted); font-size: 14px; }
.badges { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
.badge { border: 1px solid var(--line); background: rgba(255,255,255,.04); padding: 6px 10px; border-radius: 999px; font-size: 12px; color: var(--ink); }
.terminal {
  border: 1px solid var(--line);
  border-radius: 14px;
  overflow: hidden;
  background: var(--panel);
  box-shadow: 0 20px 60px rgba(0,0,0,.35);
}
.bar {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 11px 14px;
  background: linear-gradient(#18263c, #121e31);
  border-bottom: 1px solid var(--line);
}
.dot { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }
.red { background: #ff6b6b; }
.yellow { background: #ffd166; }
.green { background: #6ee7a0; }
.bar span.title { margin-left: 8px; color: var(--muted); font-size: 12px; }
pre {
  margin: 0;
  padding: 20px 22px 26px;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: Consolas, "Cascadia Mono", monospace;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--ink);
  background: linear-gradient(180deg, var(--panel), var(--panel-2));
}
footer { margin-top: 14px; color: var(--muted); font-size: 12px; text-align: right; }
"""


def build_page(title: str, text: str) -> str:
    escaped = html.escape(text)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} | {html.escape(APP_NAME)}</title>
  <style>{CSS}</style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>{html.escape(title)}</h1>
      <p>{html.escape(APP_NAME)} — captured CLI evidence</p>
      <div class="badges">
        <span class="badge">{html.escape(STUDENT_NAME)}</span>
        <span class="badge">Roll {html.escape(STUDENT_ROLL)}</span>
        <span class="badge">{html.escape(STUDENT_COURSE)} — Section {html.escape(STUDENT_SECTION)}</span>
      </div>
    </header>
    <div class="terminal">
      <div class="bar">
        <span class="dot red"></span>
        <span class="dot yellow"></span>
        <span class="dot green"></span>
        <span class="title">python main.py</span>
      </div>
      <pre>{escaped}</pre>
    </div>
    <footer>Captured from the running Python application.</footer>
  </div>
</body>
</html>
"""


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    generated = 0
    for filename, (title, source_name, extractor) in PAGES.items():
        source = EVIDENCE_DIR / source_name
        if not source.exists():
            print(f"[SKIP] {source_name} not found")
            continue
        text = source.read_text(encoding="utf-8")
        if extractor is not None:
            text = extractor(text)
        (OUTPUT_DIR / filename).write_text(build_page(title, text), encoding="utf-8")
        print(f"[OK] {OUTPUT_DIR / filename}")
        generated += 1
    print(f"Generated {generated} evidence page(s).")


if __name__ == "__main__":
    main()
