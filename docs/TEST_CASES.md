# Test Cases and Exception Handling

**Project:** Python Productivity Management System  
**Student:** Somendra Mishra — Roll No. 2601060088

---

## 1. Automated test result

```text
Ran 39 tests
OK
```

Captured output: `evidence/test_output.txt`

Run again with:

```bash
python main.py --test
```

---

## 2. Functional test matrix

| ID | Test case | Input | Expected result | Status |
|---|---|---|---|---|
| TC-01 | Add valid task | Title, category, due date, estimate | Task saved with `T0001` | Pass |
| TC-02 | Auto ID increments | Add two tasks | IDs `T0001`, `T0002` | Pass |
| TC-03 | Automatic priority — today | Due today | High | Pass |
| TC-04 | Automatic priority — 2 days | Due in 2 days | High | Pass |
| TC-05 | Automatic priority — 3 days | Due in 3 days | Medium | Pass |
| TC-06 | Automatic priority — 7 days | Due in 7 days | Medium | Pass |
| TC-07 | Automatic priority — 8 days | Due in 8 days | Low | Pass |
| TC-08 | Manual priority preserved | High priority, due date changed | Priority remains High | Pass |
| TC-09 | Auto priority recalculated | Low priority task moved to due tomorrow | Priority becomes High | Pass |
| TC-10 | Update title | New title | Title changed and saved | Pass |
| TC-11 | Update category | New category | Category changed and saved | Pass |
| TC-12 | Update tags | `exam;revision` | Tags normalised and saved | Pass |
| TC-13 | Mark complete | Actual minutes 25 | Status Completed, date today, actual 25 | Pass |
| TC-14 | Complete with blank actual | No actual minutes | Actual defaults to estimate | Pass |
| TC-15 | Delete task | Existing ID | Task removed from CSV | Pass |
| TC-16 | Search keyword | `pandas` | Matching tasks only | Pass |
| TC-17 | Search no match | `no such task` | Empty result, no crash | Pass |
| TC-18 | Filter status | Pending | Pending tasks only | Pass |
| TC-19 | Filter category | Finance | Finance tasks only | Pass |
| TC-20 | Filter priority | High | High-priority tasks only | Pass |
| TC-21 | Overdue filter | Past due, not completed | Overdue tasks only | Pass |
| TC-22 | Due-soon filter | Due within 7 days | Due-soon tasks only | Pass |
| TC-23 | Persistence round trip | Save, restart, load | Same records and values | Pass |

---

## 3. Invalid input and boundary tests

| ID | Test case | Input | Expected result | Status |
|---|---|---|---|---|
| BV-01 | Empty title | `"   "` | `ValidationError` | Pass |
| BV-02 | Title over 100 characters | 101 characters | `ValidationError` | Pass |
| BV-03 | Invalid calendar date | `2026-02-30` | `ValidationError` | Pass |
| BV-04 | Wrong date format | `02/12/2026` | `ValidationError` | Pass |
| BV-05 | Due before created | Due yesterday, created today | `ValidationError` | Pass |
| BV-06 | Future created date | Tomorrow | `ValidationError` | Pass |
| BV-07 | Completed without date | Status Completed | `ValidationError` | Pass |
| BV-08 | Completed before created | Completed date earlier | `ValidationError` | Pass |
| BV-09 | Future completed date | Tomorrow | `ValidationError` | Pass |
| BV-10 | Invalid category | `Unknown` | `ValidationError` | Pass |
| BV-11 | Invalid priority | `Urgent` | `ValidationError` | Pass |
| BV-12 | Estimated minutes = 0 | `0` | `ValidationError` | Pass |
| BV-13 | Estimated minutes = 1 | `1` | Accepted | Pass |
| BV-14 | Estimated minutes = 1440 | `1440` | Accepted | Pass |
| BV-15 | Estimated minutes = 1441 | `1441` | `ValidationError` | Pass |
| BV-16 | Actual minutes = 0 | `0` | Accepted | Pass |
| BV-17 | Actual minutes = 1441 | `1441` | `ValidationError` | Pass |
| BV-18 | Too many tags | 6 tags | `ValidationError` | Pass |
| BV-19 | Invalid tag character | `bad/tag` | `ValidationError` | Pass |
| BV-20 | Missing task update | `T9999` | `TaskNotFoundError` | Pass |
| BV-21 | Missing task delete | `T9999` | `TaskNotFoundError` | Pass |
| BV-22 | Malformed CSV row | Invalid date row | Row skipped, valid rows loaded | Pass |
| BV-23 | Missing CSV file | File absent | Header file created | Pass |
| BV-24 | Empty dataset analysis | No tasks | Zero metrics, no crash | Pass |
| BV-25 | Empty dataset charts | No tasks | Five placeholder charts | Pass |

---

## 4. Exception handling evidence

`python main.py --validate-demo` produces output such as:

```text
[HANDLED] Empty title is rejected -> Title cannot be empty.
[HANDLED] Invalid date format is rejected -> Due date is not a valid calendar date: 2026-02-30
[HANDLED] Invalid category is rejected -> Category must be one of: Work, Study, Health, Personal, Finance, Other.
[HANDLED] Estimated minutes below boundary is rejected -> Estimated minutes must be between 1 and 1440.
[HANDLED] Estimated minutes above boundary is rejected -> Estimated minutes must be between 1 and 1440.
[HANDLED] Completed task without completion date is rejected -> Completed tasks require a completed date.
[HANDLED] Missing task update is handled -> Task 'T9999' was not found.
[HANDLED] Missing task delete is handled -> Task 'T9999' was not found.
```

The validation demo uses a temporary data file, so the active task records are not modified.

---

## 5. Reliability measures

- Atomic CSV writes using a temporary file and `os.replace`
- Backup of the previous CSV before overwriting
- Malformed rows skipped with warnings
- Custom exception classes for expected errors
- File logging in `logs/app.log`
- Empty-data handling in analysis and charts
- Test isolation using temporary directories
- Confirmation before deletion
- Re-prompting for invalid dates and numbers in the CLI
