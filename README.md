# Python Productivity Management System

**Capstone Project — Task Management, Productivity Analysis and Visual Insights**

| Student | Roll No. | Course | Section |
|---|---|---|---|
| Somendra Mishra | 2601060088 | BCA (AI & DS) | C |

**GitHub profile:** [Somendra-Mishra](https://github.com/Somendra-Mishra)  
**Repository:** [python-productivity-capstone](https://github.com/Somendra-Mishra/python-productivity-capstone)

---

## 1. Project overview

This is a single Python application for managing daily tasks and understanding productivity trends. It combines:

- A menu-driven task manager
- CSV-based persistent storage
- Input validation and exception handling
- Pandas-based productivity analysis
- Matplotlib charts and an HTML dashboard
- Automated tests and captured output evidence

The application runs from one entry point:

```bash
python main.py
```

All other Python files are modules of this application, not separate projects.

---

## 2. Features

### Task management

- Add a task with title, description, category, priority, created date, due date, estimated minutes and tags
- Automatically assign priority from the due date
- Update a task field by field
- Mark a task complete and record actual minutes
- Delete a task with confirmation
- Search by keyword
- Filter by status, category, priority, overdue state or due-soon window
- Display tasks in a clean console table
- Save every change to `data/tasks.csv`

### Productivity analysis

- Total, completed, pending and in-progress tasks
- Completion rate
- Overdue tasks and overdue rate
- On-time and late completion counts
- Average turnaround time
- Average actual minutes
- Estimated and actual workload hours
- Category-level and priority-level summaries
- Weekly creation and completion trend
- Automatic written insights
- Productivity score out of 100

### Visual output

- Weekly completion trend chart
- Category distribution chart
- Status-by-priority stacked chart
- Completion-rate-by-category chart
- Estimated-vs-actual workload chart
- Self-contained HTML dashboard
- Plain-text summary and insights reports

---

## 3. Screenshots

| Main menu | Task table |
|---|---|
| ![Main menu](docs/screenshots/01_main_menu.png) | ![Task table](docs/screenshots/02_task_table.png) |

| Add task | Productivity analysis |
|---|---|
| ![Add task](docs/screenshots/03_add_task.png) | ![Analysis](docs/screenshots/04_analysis_summary.png) |

| Validation demo | Automated tests |
|---|---|
| ![Validation](docs/screenshots/05_validation_demo.png) | ![Tests](docs/screenshots/06_test_results.png) |

![Dashboard](docs/screenshots/07_dashboard.png)

---

## 4. Quick start

### Requirements

- Python 3.10 or newer
- `pandas`
- `matplotlib`

The project was tested with Python 3.14.7, pandas 3.0.6 and matplotlib 3.11.2.

### Install and run

```bash
git clone https://github.com/Somendra-Mishra/python-productivity-capstone.git
cd python-productivity-capstone

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt

python main.py --seed
python main.py
```

`--seed` resets the active data file with 40 deterministic sample records.

### One-command modes

```bash
python main.py --seed          # create fresh sample data
python main.py                 # interactive menu
python main.py --analyze       # generate metrics, charts and reports
python main.py --demo          # scripted walkthrough with evidence output
python main.py --validate-demo # invalid and boundary input demonstration
python main.py --test          # run the unittest suite
```

---

## 5. Sample data

`data/sample_tasks.csv` contains 40 records spread over eight weeks:

- Six categories: Work, Study, Health, Personal, Finance, Other
- High, Medium and Low priority tasks
- Completed, pending and in-progress tasks
- On-time, late and overdue tasks
- Estimated and actual minutes

The current sample analysis produced:

| Metric | Result |
|---|---:|
| Total tasks | 40 |
| Completed | 32 |
| Completion rate | 80.0% |
| Overdue tasks | 8 |
| On-time completion rate | 93.8% |
| Average turnaround | 1.4 days |
| Estimated workload | 44.6 hours |
| Actual workload | 36.5 hours |
| Productivity score | 84.8/100 |

---

## 6. Data dictionary

The active CSV file is `data/tasks.csv`.

| Field | Type | Required | Rule |
|---|---|---|---|
| `task_id` | text | auto | Unique ID such as `T0001` |
| `title` | text | yes | 1–100 characters |
| `description` | text | no | Maximum 300 characters |
| `category` | text | yes | Work, Study, Health, Personal, Finance, Other |
| `priority` | text | auto/manual | High, Medium, Low |
| `priority_mode` | text | yes | `auto` or `manual` |
| `status` | text | yes | Pending, In Progress, Completed |
| `created_date` | date | auto | `YYYY-MM-DD`, not in the future |
| `due_date` | date | yes | `YYYY-MM-DD`, cannot be before created date |
| `completed_date` | date | conditional | Required when status is Completed |
| `estimated_minutes` | integer | yes | 1–1440 |
| `actual_minutes` | integer | conditional | 0–1440; defaults to estimate when completed |
| `tags` | text | no | Up to 5 semicolon-separated tags |

---

## 7. Priority and category rules

### Automatic priority

| Days until due date | Priority |
|---|---|
| Overdue, today or within 2 days | High |
| 3–7 days | Medium |
| 8 or more days | Low |

A user can override priority manually. The override is stored with `priority_mode=manual` and is preserved when the due date changes. If `priority_mode=auto`, changing the due date recalculates priority.

### Categories

Categories are fixed to keep analysis and charts consistent:

`Work`, `Study`, `Health`, `Personal`, `Finance`, `Other`

`Other` is used when a task does not fit a specific category.

---

## 8. Project structure

```text
python-productivity-capstone/
├── main.py                         # single application entry point
├── requirements.txt
├── requirements-dev.txt            # optional report-generation dependency
├── README.md
├── LICENSE
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── config.py                   # constants, paths, categories
│   ├── exceptions.py               # custom exceptions
│   ├── models.py                   # Task model and validation
│   ├── storage.py                  # CSV load/save, backup, atomic write
│   ├── task_manager.py             # CRUD, search and filters
│   ├── analytics.py                # pandas metrics and insights
│   ├── charts.py                   # matplotlib charts
│   ├── reports.py                  # text reports and HTML dashboard
│   ├── display.py                  # console tables
│   ├── cli.py                      # interactive menu and flags
│   ├── demo.py                     # scripted demo and validation demo
│   └── sample_data.py              # deterministic sample generator
├── data/
│   ├── sample_tasks.csv
│   └── tasks.csv
├── charts/
│   ├── completion_trend.png
│   ├── category_distribution.png
│   ├── priority_status.png
│   ├── completion_rate_by_category.png
│   └── workload_by_category.png
├── reports/
│   ├── summary.txt
│   ├── insights.txt
│   └── dashboard.html
├── evidence/
│   ├── demo_output.txt
│   ├── validation_output.txt
│   ├── analysis_output.txt
│   ├── menu_output.txt
│   ├── add_task_output.txt
│   └── test_output.txt
├── docs/
│   ├── PLAN.md                     # Phase 1 design
│   ├── REPORT.md                   # Phase 5 report
│   ├── TEST_CASES.md               # test matrix
│   ├── Capstone_Report.html
│   ├── Capstone_Report.pdf
│   ├── evidence_html/
│   └── screenshots/
├── scripts/
│   ├── build_evidence_pages.py
│   └── __init__.py
└── tests/
    ├── __init__.py
    ├── test_task_manager.py
    ├── test_storage.py
    └── test_analytics.py
```

---

## 9. Analysis and charts

The analyzer uses Pandas to clean the task data, parse dates, calculate metrics and build summaries.

### Metrics

- Completion rate = completed tasks ÷ total tasks
- Overdue rate = overdue tasks ÷ total tasks
- On-time rate = on-time completed tasks ÷ completed tasks
- Average turnaround = mean(completed date − created date)
- Productivity score = 45% completion + 35% on-time performance + 20% overdue control

### Charts

| Chart | Purpose |
|---|---|
| Weekly completion trend | Compare task creation and completion over time |
| Category distribution | Show where work is concentrated |
| Status by priority | Show whether high-priority work is being finished |
| Completion rate by category | Compare category-level follow-through |
| Workload by category | Compare estimated and actual hours |

Charts are saved in `charts/`. A self-contained dashboard is written to `reports/dashboard.html`.

### Generated insights

The application generates observations such as:

- Completion rate is 80.0% (32 of 40 tasks completed).
- 8 task(s) are overdue, giving an overdue rate of 20.0%.
- On-time completion rate is 93.8% (30 on time, 2 late).
- Finance has the highest completion rate at 100.0%.
- Weekly completions peaked in the week starting 23 Nov 2026 with 5 completed task(s).
- Overall productivity score: 84.8/100.

---

## 10. Validation and exception handling

The application handles:

- Empty or oversized titles
- Invalid date formats and impossible dates
- Dates in the wrong order
- Invalid categories, priorities and statuses
- Estimated/actual minute boundaries
- Missing completion dates
- Non-existent task IDs
- Malformed CSV rows
- Missing data files
- Keyboard interruption and closed input streams

Custom exception classes:

- `ValidationError`
- `TaskNotFoundError`
- `StorageError`
- `AnalysisError`

CSV writes use a temporary file and `os.replace` for atomic replacement. The previous data file is copied to `data/tasks_backup.csv` before an overwrite.

Run the demonstration:

```bash
python main.py --validate-demo
```

---

## 11. Testing

Run the complete suite:

```bash
python main.py --test
```

or:

```bash
python -m unittest discover -s tests -v
```

The suite contains **39 tests** covering task management, CSV storage, analytics, charts and reports.

Test groups:

- `tests/test_task_manager.py` — CRUD, validation, priority rules, search, completion and persistence
- `tests/test_storage.py` — missing files, round trips, malformed rows and backups
- `tests/test_analytics.py` — metrics, category/priority summaries, weekly trends, empty data, charts and reports

See `docs/TEST_CASES.md` for the manual test matrix.

Captured test output: `evidence/test_output.txt`

---

## 12. Evidence and report

| Deliverable | Location |
|---|---|
| Phase 1 design | `docs/PLAN.md` |
| Final report | `docs/REPORT.md` |
| PDF report | `docs/Capstone_Report.pdf` |
| Test matrix | `docs/TEST_CASES.md` |
| Screenshots | `docs/screenshots/` |
| CLI output traces | `evidence/` |
| Charts | `charts/` |
| HTML dashboard | `reports/dashboard.html` |
| Analysis summary | `reports/summary.txt` |
| Insights | `reports/insights.txt` |

To regenerate the HTML/PDF report after changing the analysis:

```bash
pip install -r requirements-dev.txt
python -m scripts.build_report_pdf
```

The PDF export uses local Chrome or Edge in headless mode.

---

## 13. Limitations and future work

- Data is local to one machine; there is no multi-user authentication or cloud sync.
- CSV is suitable for a capstone but not for high-concurrency use.
- The application is a CLI; a future version could add a Tkinter or web dashboard.
- Charts are generated as static images rather than interactive filters.
- Future additions could include recurring tasks, reminders, habit tracking, export to PDF and GitHub-style contribution heatmaps.

---

## 14. Originality

This project was designed and implemented for the Python capstone assignment. The application code, data model, sample records, tests, charts, reports and documentation are part of this single repository.
