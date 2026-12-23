# Student & Internship Management System Using Python

**Organization:** DevTech IT Solution  
**Department:** Full Stack Development  
**Assignment ID:** DTS/FSD/PY/2026/001 (Version 1.0)  
**Technology:** Python 3.10+ (Standard Library Only)  
**Total Marks:** 100

---

## 1. Project Introduction

The **Student & Internship Management System** is a menu-driven console application developed purely with Python's standard library. It enables administrators and trainers to manage student profiles, internship program registrations, daily attendance logs, and academic performance evaluations with persistent JSON file storage.

In addition to the main system, this repository includes all **13 mandatory practical task programs** covering Python fundamentals, conditionals, loops, data structures, functions, object-oriented programming, file handling, and exception handling.

---

## 2. Objectives

- Build a modular, maintainable, and beginner-friendly Python application without external frameworks.
- Demonstrate practical implementation of every Python concept listed in the DevTech assignment syllabus.
- Persist student, internship, attendance, and performance records reliably across application restarts using JSON files.
- Validate user inputs thoroughly and handle invalid data, duplicate IDs, and missing/corrupted files gracefully.
- Provide clean documentation, sample screenshots, and standalone practical tasks ready for GitHub submission and practical evaluation.

---

## 3. Main Features

1. **Student Registration** – Auto-suggested unique IDs (`STU001`, `STU002`, ...), duplicate ID prevention, regex validation for ID, name, email, phone, and age.
2. **View Student Details** – View all students in a formatted table, filter by course using a generator, or search by name.
3. **Update Student Information** – Selective field updates (press Enter to keep existing values) with full validation.
4. **Delete Student Records** – Confirmation prompt with cascading cleanup of linked internship enrollments, attendance logs, and marks.
5. **Internship Program Management** – View programs (both academic and stipend-based), add new programs, enroll students with seat/duplicate checks, update status, view enrollments, and run set-operation analytics (union, intersection, difference).
6. **Attendance Management** – Single and bulk date-wise attendance marking (`Present`/`Absent`/`Late`), attendance history and percentage calculation, date lookup, and low-attendance alerts (`< 75%`).
7. **Marks & Performance Management** – Bulk or single subject marks entry, report cards with recursive total calculation, percentage, letter grades, `match-case` remarks, lambda-sorted leaderboard, and subject-wise averages.
8. **Search Student by ID** – Consolidated student profile displaying personal details, linked internships, attendance summary, and academic performance.
9. **File Storage & Reports** – System dashboard summary, JSON file status monitor, manual save/reload, and timestamped activity log (`data/activity.log`).
10. **Menu-Driven User Interface** – Clean numbered menus powered by `while` loops and `match-case` statements with graceful error recovery.
11. **Kaggle Dataset Explorer (1,000,000 Records)** – Stream, paginate, search by `student_id`, filter by grade/score/attendance/study hours, inspect Top/Bottom 10 performers (`heapq`), view cached statistics, and export filtered subsets to JSON—without altering the raw CSV or loading all 1 million rows into memory.

---

## 4. Technologies Used

- **Language:** Python 3.10+ (uses `match-case` syntax; verified on Python 3.13.2)
- **Libraries (Standard Library Only):**
  - `abc` (Abstract Base Classes)
  - `collections` (`Counter` for dataset profiling)
  - `csv` (Streaming `csv.DictReader` over the 1M-row Kaggle dataset)
  - `datetime` (Dates, timestamps, duration calculations)
  - `hashlib` (SHA-256 integrity checksum for the raw Kaggle CSV)
  - `heapq` (Single-pass Top-10 / Bottom-10 performer queries)
  - `json` (Persistent structured storage, cached summary & filtered exports)
  - `math` (Pearson correlation calculation)
  - `os` (Safe file paths and atomic file replacement)
  - `re` (Regular expression validation)
  - `typing` (Type hints for clarity)
- **External Dependencies:** None (see [requirements.txt](requirements.txt))

---

## 5. Project Folder Structure

```text
Student_Internship_Management_System/
│
├── main.py                              # Menu-driven application entry point
├── README.md                            # Project documentation
├── requirements.txt                     # Confirms stdlib-only setup
├── .gitignore                           # Excludes cache & runtime log files
│
├── models/
│   ├── __init__.py
│   ├── student.py                       # Person (ABC), Student, Mentor classes
│   └── internship.py                    # InternshipProgram & StipendInternship
│
├── services/
│   ├── __init__.py
│   ├── student_service.py               # Student CRUD, StudentIterator, generator
│   ├── internship_service.py            # Programs, enrollment, set analytics
│   ├── attendance_service.py            # Attendance tracking & low-attendance alerts
│   ├── performance_service.py           # Recursive totals, grades, lambda leaderboard
│   └── dataset_service.py               # Streaming Kaggle CSV reader, analyzer & JSON exporter
│
├── utils/
│   ├── __init__.py
│   ├── exceptions.py                    # Custom application exceptions
│   ├── validation.py                    # Regex & input validation helpers
│   └── file_handler.py                  # Safe JSON I/O & append-mode activity log
│
├── data/
│   ├── raw/
│   │   └── student_performance.csv      # Preserved original Kaggle dataset (1,000,000 rows, 26.71 MB)
│   ├── dataset_summary.json             # Cached full analysis generated from the raw CSV
│   ├── students.json                    # Persistent managed student records (CRUD)
│   ├── internships.json                 # Persistent programs & enrollments
│   ├── attendance.json                  # Persistent date-wise attendance
│   └── performance.json                 # Persistent subject-wise marks
│
├── practical_tasks/
│   ├── task_01_personal_info.py         # Variables, data types, type casting
│   ├── task_02_operations.py            # Arithmetic, comparison, logical operators
│   ├── task_03_even_odd.py              # Even/odd & sign check (nested if)
│   ├── task_04_largest_number.py        # Largest of three numbers (nested if)
│   ├── task_05_multiplication_table.py  # Tables with for, while, nested loops
│   ├── task_06_string_palindrome.py     # String reversal & palindrome check
│   ├── task_07_crud_operations.py       # CRUD using lists & dictionaries
│   ├── task_08_marks_grades.py          # Functions, recursion, grades, match-case
│   ├── task_09_student_class.py         # Student class & encapsulation
│   ├── task_10_inheritance_polymorphism.py # Abstraction, inheritance, polymorphism
│   ├── task_11_file_handling.py         # File modes ('w', 'r', 'a') & JSON
│   ├── task_12_exception_handling.py    # try/except/else/finally & custom error
│   └── task_13_menu_driven.py           # Standalone menu-driven task manager
│
└── screenshots/                         # Real terminal execution screenshots
```

---

## 6. Python Concepts Demonstrated

| Category | Concepts | Where Implemented |
| :--- | :--- | :--- |
| **A. Fundamentals** | Variables, data types, type casting, I/O, operators, comments | `task_01`, `task_02`, `utils/validation.py`, all modules |
| **B. Conditionals** | `if`/`elif`/`else`, nested `if`, logical & comparison operators, `match-case` | `task_03`, `task_04`, `main.py`, `internship_service.py`, `performance_service.py` |
| **C. Loops** | `for`, `while`, nested loops, `break`, `continue`, `pass`, `range()` | `task_05`, `task_13`, `main.py`, `models/student.py`, `internship_service.py` |
| **D. Data Structures** | Strings/methods, lists/methods, tuples, sets & set ops (`\|`, `&`, `-`), dicts/methods, list/set/dict comprehensions | `task_06`, `task_07`, `models/`, `services/student_service.py`, `internship_service.py`, `performance_service.py` |
| **E. Functions** | Definitions, default & keyword args, return values, `lambda`, recursion, built-ins | `task_08`, `performance_service.py` (`recursive_total_marks`), `student_service.py`, `utils/validation.py` |
| **F. OOP** | Classes/objects, `__init__`, class & instance variables, inheritance, encapsulation (`@property`), polymorphism, abstraction (`ABC`), method overriding | `models/student.py`, `models/internship.py`, `task_09`, `task_10` |
| **G. Advanced Python** | Modules/packages, imports, `try`/`except`/`else`/`finally`, custom exceptions, file I/O (`r`/`w`/`a`), JSON, `datetime`, `re`, iterators & generators | `utils/file_handler.py`, `utils/validation.py`, `utils/exceptions.py`, `services/student_service.py`, `attendance_service.py`, `task_11`, `task_12` |

---

## 7. Explanation of Main Modules

- **`main.py`** – Implements `ManagementApp`, which initializes the four service layers, presents the 10-option menu, routes commands using `match-case`, formats tables, and safely saves data on exit.
- **`models/student.py`** – Defines abstract base class `Person(ABC)` with encapsulated `_email` and `__phone` attributes, inherited by `Student` and `Mentor`. Handles JSON serialization (`to_dict` / `from_dict`).
- **`models/internship.py`** – Defines `InternshipProgram` and its subclass `StipendInternship`, overriding `get_program_type()` and `to_dict()`, and computing duration via `datetime.strptime`.
- **`utils/exceptions.py`** – Custom exception hierarchy (`SIMSError`, `DuplicateIDError`, `RecordNotFoundError`, `ValidationError`) for clean, predictable error handling.
- **`utils/validation.py`** – Compiled regex patterns and validator functions for IDs, names, emails, 10-digit phone numbers, dates, ages, marks, and attendance status, plus retry loop helpers.
- **`utils/file_handler.py`** – Safe JSON persistence using temporary-file replacement (`os.replace`). Missing files start cleanly; corrupted JSON files are automatically backed up (`*.corrupt_<timestamp>`) so no data is silently lost. Also manages `data/activity.log` using append mode (`'a'`).
- **`services/`** – Four focused service classes (`StudentService`, `InternshipService`, `AttendanceService`, `PerformanceService`) keeping business logic completely separate from terminal UI code.

---

## 8. How to Run the Application

### Prerequisites
- Python **3.10 or newer** installed (`python --version`).

### Run the Main Management System
```bash
cd Student_Internship_Management_System
python main.py
```

### Run Any Individual Practical Task
```bash
python practical_tasks/task_01_personal_info.py
python practical_tasks/task_02_operations.py
python practical_tasks/task_03_even_odd.py
python practical_tasks/task_04_largest_number.py
python practical_tasks/task_05_multiplication_table.py
python practical_tasks/task_06_string_palindrome.py
python practical_tasks/task_07_crud_operations.py
python practical_tasks/task_08_marks_grades.py
python practical_tasks/task_09_student_class.py
python practical_tasks/task_10_inheritance_polymorphism.py
python practical_tasks/task_11_file_handling.py
python practical_tasks/task_12_exception_handling.py
python practical_tasks/task_13_menu_driven.py
```

---

## 9. Kaggle Dataset Integration & Documentation

### Data Transparency
This project clearly separates two data sources:
1. **Kaggle Dataset (`data/raw/student_performance.csv`)** – The untouched original CSV provided by the user containing **1,000,000 records** (read-only; never overwritten or replaced). Because the source file only contains numeric metrics and grades (no personal names, emails, or phone numbers), **no fake names or personal details are invented** when displaying or exporting Kaggle records.
2. **Managed Institute Records (`data/students.json`, `internships.json`, `attendance.json`, `performance.json`)** – Local sample records used to exercise full CRUD registration, internship enrollment, daily attendance, and subject-wise marks workflows.

### Source, Size & License
- **Dataset Title:** Student Performance Dataset
- **Author:** Nabeel Qureshi (`nabeelqureshitiii`)
- **Source URL:** https://www.kaggle.com/datasets/nabeelqureshitiii/student-performance-dataset
- **License:** Check the **Data Card** metadata sidebar on the Kaggle dataset page linked above for the exact license terms.
- **Data Nature:** Large-scale **synthetic** student performance benchmark dataset published on Kaggle (not real personally identifiable students).
- **File Location:** `data/raw/student_performance.csv` (preserved verbatim)
- **File Size:** `28,012,365 bytes` (`26.71 MB`)
- **SHA-256 Checksum:** `1f592eb3730fec886dd0c8c22783e5cd68e116b1482b663c197f3db98bd57be1`
- **Total Rows:** `1,000,000` (0 duplicate `student_id` values)
- **Columns:** `6` (0 missing values across all columns)

### Schema & Verified Column Profile

| Column | Inferred Type | Missing | Min | Max | Mean |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `student_id` | `int` | 0 | 1 | 1,000,000 | 500,000.50 |
| `weekly_self_study_hours` | `float` | 0 | 0.0 | 40.0 | 15.03 |
| `attendance_percentage` | `float` | 0 | 50.0 | 100.0 | 84.71 |
| `class_participation` | `float` | 0 | 0.0 | 10.0 | 5.99 |
| `total_score` | `float` | 0 | 9.4 | 100.0 | 84.28 |
| `grade` | `str` (`A`–`F`) | 0 | — | — | — |

### Key Analytical Findings (Computed via Python `csv` & `math`)

| Grade | Students | Share | Avg Score | Avg Study Hrs/Wk | Avg Attendance | Avg Participation |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | 548,644 | 54.86% | 96.04 | 19.38 | 84.71% | 5.99 |
| **B** | 258,174 | 25.82% | 77.95 | 12.12 | 84.70% | 5.99 |
| **C** | 141,980 | 14.20% | 63.56 | 7.69 | 84.73% | 5.98 |
| **D** | 44,998 | 4.50% | 49.38 | 3.76 | 84.72% | 5.99 |
| **F** | 6,204 | 0.62% | 35.47 | 1.52 | 84.97% | 5.98 |

- **Attendance Bands:** `< 75%` (at risk): **157,394** (15.74%) | `75%–89.9%`: **532,085** (53.21%) | `90%–100%`: **310,521** (31.05%)
- **Pearson Correlation with `total_score`:**
  - `weekly_self_study_hours`: **`r = +0.8122`** (strong positive correlation)
  - `attendance_percentage`: **`r = -0.0010`** (near-zero linear correlation)
  - `class_participation`: **`r = +0.0007`** (near-zero linear correlation)

### How `csv` and `json` Work Together
- `services/dataset_service.py` streams `data/raw/student_performance.csv` row-by-row with `csv.DictReader` and a Python generator (`yield`), keeping RAM usage low even on 1,000,000 rows.
- Running full analysis saves the computed profile into `data/dataset_summary.json` so subsequent analytics views load instantaneously.
- Filtered search results or individual Kaggle records can be exported cleanly to JSON files inside `data/exports/` (gitignored to keep the repo tidy).

---

## 10. JSON Data Storage Explanation

All application state is persisted inside `data/`:

- **`data/raw/student_performance.csv`** – Original untouched Kaggle dataset (read-only).
- **`data/dataset_summary.json`** – Cached statistical analysis generated from the raw CSV.
- **`data/students.json`** – JSON array of managed student objects (`student_id`, `full_name`, `age`, `email`, `phone`, `course`, `year`, `registered_on`).
- **`data/internships.json`** – JSON array of internship programs (includes `program_type` to restore `InternshipProgram` vs `StipendInternship`, skills list, and nested `enrollments` dictionary).
- **`data/attendance.json`** – Nested JSON object mapping `student_id -> {YYYY-MM-DD: "Present" | "Absent" | "Late"}`.
- **`data/performance.json`** – Nested JSON object mapping `student_id -> {subject_name: score}`.
- **`data/activity.log`** – Created automatically at runtime using append mode (`'a'`) to record timestamped operations and warnings (excluded from Git via `.gitignore`).

**Safety features:**
- Every mutation (create/update/delete) saves immediately using a temp file followed by `os.replace`.
- Missing files initialize cleanly with empty collections instead of crashing.
- Corrupted JSON files are backed up automatically with a timestamp and reported clearly to the user.

---

## 11. Sample Menu & Outputs

### Main Menu
```text
====================================================================
  STUDENT & INTERNSHIP MANAGEMENT SYSTEM - DEVTECH IT SOLUTION
====================================================================
  1. Student Registration
  2. View Student Details
  3. Update Student Information
  4. Delete Student Record
  5. Internship Program Registration & Management
  6. Attendance Management
  7. Marks and Performance Management
  8. Search Student by ID
  9. File Storage, Reports & Activity Log
 10. Kaggle Dataset Explorer (1,000,000 Records)
  0. Exit
--------------------------------------------------------------------
  Enter your choice (0-10):
```

### Screenshots (Actual Execution Outputs)
All screenshots captured from live runs are saved inside `screenshots/`:

- [Screenshot 2026-12-23 192910.png](screenshots/Screenshot%202026-12-23%20192910.png)
- [Screenshot 2026-12-23 192921.png](screenshots/Screenshot%202026-12-23%20192921.png)
- [Screenshot 2026-12-23 192928.png](screenshots/Screenshot%202026-12-23%20192928.png)
- [Screenshot 2026-12-23 192940.png](screenshots/Screenshot%202026-12-23%20192940.png)
- [Screenshot 2026-12-23 192946.png](screenshots/Screenshot%202026-12-23%20192946.png)
- [Screenshot 2026-12-23 192952.png](screenshots/Screenshot%202026-12-23%20192952.png)
- [Screenshot 2026-12-23 192957.png](screenshots/Screenshot%202026-12-23%20192957.png)

---

## 12. Assignment Evaluation Rubric Mapping

| Evaluation Criteria | Max Marks | How Covered |
| :--- | :---: | :--- |
| Python Fundamentals | 15 | Tasks 1–2, type casting, regex/numeric validation, formatted CLI output |
| Conditional Statements & Loops | 10 | Tasks 3–5, `match-case` menus, nested `if` eligibility, `while`/`for`/nested loops |
| Data Structures | 15 | Tasks 6–7, tuples, lists, dicts, sets & set ops, all 3 comprehensions |
| Functions | 10 | Task 8, default/keyword args, recursion, `lambda` sorting, built-ins |
| Object-Oriented Programming | 20 | Tasks 9–10, `Person(ABC)`, `Student`, `Mentor`, `InternshipProgram`, `StipendInternship` |
| File Handling & Exception Handling | 10 | Tasks 11–12, safe JSON persistence, append logging, custom exceptions, corruption recovery |
| Main Project Implementation | 15 | Complete 10-feature Student & Internship Management System with pre-seeded data |
| Code Quality & GitHub Submission | 5 | Modular packages, docstrings, comments, `.gitignore`, README, real screenshots |
| **Total** | **100** | **All criteria addressed** |

---

## 13. Uploading to GitHub

> **Note:** `data/raw/student_performance.csv` is **26.71 MB**, which fits under GitHub's 100 MB per-file limit. If your instructor prefers a lighter repo without committing the raw CSV, add `data/raw/*.csv` to `.gitignore` and include the Kaggle download link in this README.

```bash
cd Student_Internship_Management_System
git init
git add .
git commit -m "Complete DevTech Student & Internship Management System"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git push -u origin main
```
