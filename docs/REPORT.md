# Python Productivity Management System

## Capstone Project Report

**Student:** Somendra Mishra  
**Roll No.:** 2601060088  
**Course:** BCA (AI & DS)  
**Section:** C  
**GitHub:** [https://github.com/Somendra-Mishra](https://github.com/Somendra-Mishra)  
**Repository:** [https://github.com/Somendra-Mishra/python-productivity-capstone](https://github.com/Somendra-Mishra/python-productivity-capstone)

---

## Abstract

The Python Productivity Management System is a single application for recording tasks, tracking completion and understanding productivity patterns. It uses a menu-driven command-line interface, CSV file storage, Pandas for analysis and Matplotlib for visualisations. The system supports task creation, search, update, completion and deletion, with validation and exception handling for invalid inputs. A deterministic sample of 40 tasks is included for demonstration. The current analysis shows an 80.0% completion rate, a 93.8% on-time rate, eight overdue tasks and a productivity score of 84.8 out of 100. Five labelled charts and a self-contained HTML dashboard present the results. The project includes 39 automated tests, captured output traces, screenshots and a short report.

---

## 1. Introduction

Task management is a common productivity problem. Tasks are often stored in notes, chats or memory, which makes it difficult to identify overdue work, compare categories or measure progress. A simple task list records what needs to be done, but it does not explain how work is progressing.

This project addresses that gap by combining task management with analysis and visualisation in one Python application. The system is intentionally local and file-based so that it is easy to run, inspect and submit. It demonstrates practical use of Python data structures, CSV files, validation, exception handling, Pandas and Matplotlib.

### Objectives

- Build a complete task-management flow.
- Store records reliably in CSV.
- Apply clear category and priority rules.
- Analyse completion and workload patterns.
- Generate labelled charts and written insights.
- Test valid, invalid and boundary inputs.
- Document the system with screenshots and evidence.

---

## 2. System design

### 2.1 Architecture

The application has one entry point, `main.py`, and a set of internal modules:

| Module | Responsibility |
|---|---|
| `models.py` | Task data model, date parsing, validation and priority rules |
| `storage.py` | CSV loading, saving, backup and malformed-row handling |
| `task_manager.py` | Add, update, delete, search, filter and complete operations |
| `analytics.py` | Pandas metrics, summaries and insights |
| `charts.py` | Five Matplotlib charts |
| `reports.py` | Text reports and HTML dashboard |
| `display.py` | Console tables |
| `cli.py` | Menu and command-line flags |
| `demo.py` | Scripted walkthrough and validation evidence |
| `sample_data.py` | Deterministic sample data generation |

### 2.2 Data model

Each task has the following fields:

| Field | Purpose |
|---|---|
| `task_id` | Unique identifier |
| `title` | Short task name |
| `description` | Optional detail |
| `category` | Work, Study, Health, Personal, Finance or Other |
| `priority` | High, Medium or Low |
| `priority_mode` | Auto or manual |
| `status` | Pending, In Progress or Completed |
| `created_date` | Creation date |
| `due_date` | Deadline |
| `completed_date` | Completion date |
| `estimated_minutes` | Planned effort |
| `actual_minutes` | Actual effort |
| `tags` | Optional search labels |

### 2.3 Priority rules

Automatic priority is based on the number of days until the due date:

- High: overdue, today or within 2 days
- Medium: 3–7 days
- Low: 8 or more days

A manual priority is stored with `priority_mode=manual` and is not overwritten when the due date changes. Automatic priorities are recalculated when the due date changes.

### 2.4 Storage

Tasks are stored in `data/tasks.csv`. CSV was selected because it is readable, easy to inspect and directly compatible with Pandas. The storage layer creates a backup before overwriting and writes through a temporary file followed by an atomic replacement. Malformed rows are skipped with a warning instead of stopping the application.

---

## 3. Implementation

### 3.1 Task management

The main menu provides options to add, view/search, update, complete and delete tasks. Every operation validates its input and saves the complete task collection to CSV. The search function matches keywords across IDs, titles, descriptions, categories, priorities, statuses and tags. Filters support status, category, priority, overdue state and a seven-day due-soon window.

![Main menu](screenshots/01_main_menu.png)

*Figure 1: Main menu of the application.*

### 3.2 Adding a task

The add-task flow prompts for a title, description, category, priority, created date, due date, estimated minutes, tags and status. Pressing Enter accepts sensible defaults. Automatic priority is assigned when no priority is selected.

![Add task workflow](screenshots/03_add_task.png)

*Figure 2: Adding a task and receiving an automatic Medium priority.*

### 3.3 Viewing and searching tasks

Tasks are displayed in a console table with ID, title, category, priority, status, due date, estimate and actual minutes. The table is sorted by due date, then priority.

![Task table](screenshots/02_task_table.png)

*Figure 3: Task list with 40 sample records.*

### 3.4 Updating and completing tasks

The update menu lets the user change one field at a time. When a task is marked complete, the application records today's date and the actual minutes. If actual minutes are left blank, the estimate is used.

### 3.5 Validation and exception handling

The system handles invalid dates, impossible dates, empty titles, invalid categories, out-of-range minutes, missing completion dates, non-existent IDs and malformed CSV rows. Expected errors use custom exception classes and produce friendly messages rather than tracebacks.

![Validation demo](screenshots/05_validation_demo.png)

*Figure 4: Validation and exception-handling demonstration.*

---

## 4. Productivity analysis and results

The sample dataset contains 40 tasks across six categories, spread over eight weeks. It includes completed, pending and in-progress work, with on-time, late and overdue examples.

### 4.1 Headline metrics

| Metric | Result |
|---|---:|
| Total tasks | 40 |
| Completed | 32 |
| Pending | 5 |
| In progress | 3 |
| Completion rate | 80.0% |
| Overdue tasks | 8 |
| Overdue rate | 20.0% |
| On-time completion rate | 93.8% |
| On-time / late | 30 / 2 |
| Average turnaround | 1.4 days |
| Average actual minutes | 68.4 minutes |
| Estimated workload | 44.6 hours |
| Actual workload | 36.5 hours |
| Productivity score | 84.8 / 100 |

The productivity score uses a transparent formula:

```text
Score = 45% completion rate
      + 35% on-time rate
      + 20% overdue control
```

### 4.2 Category summary

| Category | Total | Completed | Completion rate | On-time rate | Overdue |
|---|---:|---:|---:|---:|---:|
| Work | 8 | 6 | 75.0% | 100.0% | 2 |
| Study | 8 | 6 | 75.0% | 83.3% | 2 |
| Health | 8 | 6 | 75.0% | 100.0% | 2 |
| Personal | 8 | 6 | 75.0% | 100.0% | 2 |
| Finance | 8 | 8 | 100.0% | 87.5% | 0 |
| Other | 0 | 0 | 0.0% | 0.0% | 0 |

Finance has the highest completion rate. Work, Study, Health and Personal each have two overdue tasks, which suggests that pending work is distributed across categories rather than concentrated in one area.

### 4.3 Priority summary

| Priority | Total | Pending | In Progress | Completed | Completion rate |
|---|---:|---:|---:|---:|---:|
| High | 8 | 0 | 0 | 8 | 100.0% |
| Medium | 16 | 0 | 3 | 13 | 81.2% |
| Low | 16 | 5 | 0 | 11 | 68.8% |

High-priority tasks are fully completed in the sample. Low-priority tasks account for all five pending records, which is consistent with lower urgency but also creates a backlog risk.

### 4.4 Weekly trend

The weekly trend shows task creation and completion across nine calendar weeks. Completion activity remains relatively stable, with a peak of five completed tasks in the week starting 23 November 2026.

![Weekly completion trend](../charts/completion_trend.png)

*Figure 5: Weekly creation and completion trend.*

### 4.5 Visual insights

![Category distribution](../charts/category_distribution.png)

*Figure 6: Task distribution by category.*

![Status by priority](../charts/priority_status.png)

*Figure 7: Status distribution by priority.*

![Completion rate by category](../charts/completion_rate_by_category.png)

*Figure 8: Completion rate by category.*

![Workload by category](../charts/workload_by_category.png)

*Figure 9: Estimated versus actual workload.*

### 4.6 Generated insights

The application produces the following observations:

- Completion rate is 80.0% (32 of 40 tasks completed).
- 8 tasks are overdue, giving an overdue rate of 20.0%.
- On-time completion rate is 93.8% (30 on time, 2 late).
- Work is the most active category with 8 tasks.
- Finance has the highest completion rate at 100.0%.
- Work carries the largest estimated workload at 8.9 hours.
- Weekly completions peaked in the week starting 23 November 2026 with 5 completed tasks.
- High-priority tasks have a 100.0% completion rate.
- Average turnaround time is 1.4 days, with 68.4 average actual minutes per completed task.
- Overall productivity score: 84.8/100.

![Analysis output](screenshots/04_analysis_summary.png)

*Figure 10: Console analysis output.*

---

## 5. Dashboard

The application generates a self-contained HTML dashboard with summary cards, insights, charts and data tables. The dashboard can be opened in a browser and used as a visual report.

![Dashboard](screenshots/07_dashboard.png)

*Figure 11: Generated HTML dashboard.*

The dashboard is stored at `reports/dashboard.html`. It embeds chart images directly, so it works without a web server.

---

## 6. Testing

The project contains 39 automated tests using Python's built-in `unittest` framework.

| Test area | Coverage |
|---|---|
| Task manager | Add, update, delete, search, filters, completion, persistence |
| Validation | Empty titles, invalid dates, categories, priorities, statuses |
| Boundaries | Minutes 0/1/1440/1441, priority days 0/2/3/7/8 |
| Storage | Missing files, round trips, malformed rows, backups |
| Analytics | Metrics, category and priority summaries, weekly trends |
| Robustness | Empty datasets, placeholder charts, report generation |

```text
Ran 39 tests
OK
```

![Test results](screenshots/06_test_results.png)

*Figure 12: Automated test output.*

The manual test matrix is documented in `docs/TEST_CASES.md`. Captured evidence is available in `evidence/test_output.txt` and `evidence/validation_output.txt`.

---

## 7. Discussion

The sample results show a strong completion rate and a high on-time rate, but overdue work remains at 20%. The category summaries show that overdue tasks are spread evenly across Work, Study, Health and Personal. This suggests that the backlog is not caused by one category alone. Low-priority tasks contain all five pending records, which may be acceptable in the short term but could become a problem if they remain unfinished.

The weekly trend is relatively stable, with five to six created tasks per week and three to five completions per week. This is a healthy but slightly uneven flow. A user could use the trend to compare busy weeks with completion output.

The productivity score is useful as a single summary, but it should not replace the detailed metrics. A high completion rate can hide late work, and a high on-time rate can hide a small number of completed tasks. The dashboard presents both together.

---

## 8. Limitations and future work

### Limitations

- The application is single-user and local.
- CSV is not designed for concurrent access.
- The interface is a CLI rather than a graphical application.
- Charts are static images.
- The sample data is generated rather than collected from a real user.

### Future improvements

- Add a Tkinter or web dashboard for data entry.
- Add recurring tasks and reminders.
- Add JSON export and import.
- Add calendar integration.
- Add interactive filters to the dashboard.
- Add a habit tracker and contribution heatmap.
- Add user accounts and encrypted storage.

---

## 9. Conclusion

The Python Productivity Management System meets the capstone requirements in one integrated application. It manages tasks, stores records in CSV, validates input, handles errors, analyses productivity with Pandas and generates labelled visual insights with Matplotlib. The sample run demonstrates an 80.0% completion rate, a 93.8% on-time rate and a productivity score of 84.8/100. The project includes automated tests, sample records, screenshots, charts, output traces and documentation, making the results reproducible and easy to demonstrate.

---

## Appendix A — How to run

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

Other modes:

```bash
python main.py --analyze
python main.py --demo
python main.py --validate-demo
python main.py --test
```

## Appendix B — Evidence files

| File | Description |
|---|---|
| `evidence/menu_output.txt` | Interactive menu and task table trace |
| `evidence/add_task_output.txt` | Add-task workflow trace |
| `evidence/analysis_output.txt` | Full analysis and chart generation trace |
| `evidence/validation_output.txt` | Invalid and boundary input demonstration |
| `evidence/demo_output.txt` | Complete scripted walkthrough |
| `evidence/test_output.txt` | Automated test results |
| `reports/summary.txt` | Plain-text analysis report |
| `reports/insights.txt` | Generated insights |
| `reports/dashboard.html` | Visual dashboard |
| `docs/screenshots/` | Screenshots used in this report |
