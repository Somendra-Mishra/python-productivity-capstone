# Phase 1 — Task Management Design and Planning

**Project:** Python Productivity Management System  
**Student:** Somendra Mishra  
**Roll No.:** 2601060088  
**Course:** BCA (AI & DS) — Section C

---

## 1. Problem statement

Students and early-career professionals often track tasks in scattered notes, messages and memory. This makes it difficult to answer basic questions:

- What work is still pending?
- Which tasks are overdue?
- Which categories take the most time?
- Am I completing work on time?
- Are my completion rates improving over time?

The goal is to build one integrated Python application that manages tasks, stores them reliably, analyses productivity patterns with Pandas and produces visual insights with Matplotlib.

---

## 2. Objectives

1. Provide a complete task-management flow: add, view, search, update, complete and delete.
2. Store records in a human-readable CSV file.
3. Apply clear priority and category rules.
4. Validate user input and handle expected errors without crashing.
5. Calculate meaningful productivity metrics with Pandas.
6. Generate labelled charts and a dashboard.
7. Provide automated tests, sample records, screenshots and documentation.

---

## 3. Scope

### In scope

- Single-user, local desktop CLI application
- CSV persistence
- Task CRUD and search
- Priority automation and manual override
- Completion tracking
- Productivity metrics and charts
- Test suite and evidence capture

### Out of scope

- Multi-user accounts
- Cloud synchronisation
- Mobile application
- Real-time collaboration
- External calendar or email integration

---

## 4. User flow

```mermaid
flowchart TD
    A[Start: python main.py] --> B[Load tasks from data/tasks.csv]
    B --> C{Main menu}
    C -->|1| D[Add task]
    C -->|2| E[View / search tasks]
    C -->|3| F[Update task]
    C -->|4| G[Mark task complete]
    C -->|5| H[Delete task]
    C -->|6| I[Analyse productivity]
    C -->|7| J[Validation demo]
    C -->|8| K[Run tests]
    C -->|9| L[Exit]
    D --> M[Validate input]
    F --> M
    G --> M
    H --> N[Confirm]
    M --> O[Save to CSV]
    N --> O
    O --> C
    I --> P[Pandas metrics]
    P --> Q[Matplotlib charts]
    Q --> R[summary.txt / insights.txt / dashboard.html]
    R --> C
    J --> C
    K --> C
    L --> S[Goodbye]
```

### Typical task flow

1. User adds a task with title, category, due date and estimated time.
2. The system assigns an ID and automatic priority.
3. User searches or filters the task list.
4. User updates details or marks the task complete.
5. The system saves the change to CSV.
6. User runs the analysis to see completion trends and charts.

---

## 5. Task data fields

| Field | Type | Required | Purpose |
|---|---|---|---|
| `task_id` | text | auto | Unique identifier such as `T0001` |
| `title` | text | yes | Short task name |
| `description` | text | no | Additional context |
| `category` | text | yes | Grouping for analysis |
| `priority` | text | auto/manual | Urgency level |
| `priority_mode` | text | yes | Shows whether priority is automatic or manual |
| `status` | text | yes | Pending, In Progress or Completed |
| `created_date` | date | auto | When the task was created |
| `due_date` | date | yes | Deadline |
| `completed_date` | date | conditional | Date finished |
| `estimated_minutes` | integer | yes | Planned effort |
| `actual_minutes` | integer | conditional | Real effort |
| `tags` | text | no | Optional labels for search |

### Validation rules

- Title: 1–100 characters after trimming
- Description: maximum 300 characters
- Dates: strict `YYYY-MM-DD`; valid calendar dates only
- Created date: cannot be in the future
- Due date: cannot be earlier than the created date
- Completed date: required for completed tasks; cannot be before creation or after today
- Estimated minutes: 1–1440
- Actual minutes: 0–1440
- Tags: maximum 5, each 20 characters or fewer
- Status: Pending, In Progress or Completed

---

## 6. Category logic

The system uses six fixed categories:

| Category | Typical use |
|---|---|
| Work | Projects, meetings, reports, professional tasks |
| Study | Revision, assignments, lectures, practice |
| Health | Exercise, sleep, meals, appointments |
| Personal | Errands, family, hobbies, home |
| Finance | Bills, budgets, savings, payments |
| Other | Anything that does not fit the above |

Fixed categories make charts consistent and prevent spelling variants from splitting the analysis.

---

## 7. Priority rules

Priority can be assigned automatically or manually.

### Automatic priority

| Days until due | Priority |
|---|---|
| Overdue, today or within 2 days | High |
| 3–7 days | Medium |
| 8 or more days | Low |

### Manual priority

The user can choose High, Medium or Low. The system stores `priority_mode=manual` so a later due-date change does not overwrite the user's choice.

If the mode is `auto`, changing the due date recalculates priority.

---

## 8. Storage design

- Primary file: `data/tasks.csv`
- Sample file: `data/sample_tasks.csv`
- Encoding: UTF-8
- One header row followed by one row per task
- CSV is used because it is human-readable and directly compatible with Pandas
- Before overwriting, the previous file is copied to `data/tasks_backup.csv`
- Writes use a temporary file followed by `os.replace` for atomic replacement
- Malformed rows are skipped with a warning rather than crashing the application

### Expected CSV format

```text
task_id,title,description,category,priority,priority_mode,status,created_date,due_date,completed_date,estimated_minutes,actual_minutes,tags
T0001,Prepare capstone proposal,Sample record,Work,High,auto,Completed,2026-10-07,2026-10-09,2026-10-07,30,15,work;capstone
```

---

## 9. Expected outputs

| Output | Format | Purpose |
|---|---|---|
| Task list | Console table | Human-readable task view |
| Active data | CSV | Persistent storage |
| Analysis summary | TXT | Metrics and tables |
| Insights | TXT | Written observations |
| Dashboard | HTML | Visual report |
| Charts | PNG | Submission evidence |
| Test output | TXT | Phase 4 evidence |
| Screenshots | PNG | Report and demonstration |

---

## 10. Module design

| Module | Responsibility |
|---|---|
| `models.py` | Task data model, dates, validation, priority rules |
| `storage.py` | CSV read/write, backup, malformed-row handling |
| `task_manager.py` | CRUD, search, filters, persistence orchestration |
| `analytics.py` | Pandas metrics, summaries and insights |
| `charts.py` | Matplotlib chart generation |
| `reports.py` | Text reports and HTML dashboard |
| `display.py` | Console tables |
| `cli.py` | Menu, prompts and command-line flags |
| `demo.py` | Scripted walkthrough and validation evidence |
| `sample_data.py` | Deterministic sample records |

---

## 11. Success criteria

- The application starts with one command and stays in one menu loop.
- All task changes are saved and survive a restart.
- Invalid input produces a friendly message, not a traceback.
- Analysis runs on valid and empty data.
- Five labelled charts are generated.
- At least 30 automated tests pass.
- README, report, sample data, charts, screenshots and output traces are included in the repository.

---

## 12. Phase 1 checklist

- [x] Problem clarified
- [x] Task fields identified
- [x] Category logic defined
- [x] Priority rules defined
- [x] Storage method selected
- [x] Output formats planned
- [x] User flow documented
- [x] Module structure planned
