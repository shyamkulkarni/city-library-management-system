# City Library Management System (Python)

A small command-line library system written in plain Python. It stores books and members, issues and returns books with validation, keeps a borrow log, and answers simple reporting questions such as "which books in this genre are available?" and "which genre is borrowed most?". Running the script plays a scripted demo on sample data; an interactive 12-option menu is included for manual use.

## Problem

A neighbourhood library needs a lightweight tool for its day-to-day work:

- keep a record of every book (ID, title, author, genre, and whether it is on the shelf or issued);
- keep a record of members (ID, name, age, phone) and the books each one currently holds;
- let a member borrow a book only if it is available, and mark it available again on return;
- log every issue and return;
- answer a few questions on demand: available books in a genre, members who currently have books, title/author search, and the most popular genre based on issues.

The code had to be split into small reusable functions with clear checks (for example, refusing to issue a book that is already out).

## Approach

- **Data model:** two dictionaries keyed by generated IDs (`BK001…` for books, `M001…` for members) give direct lookup; a list of dicts is the borrow log.
- **Availability** is a field on the book record, so status checks never scan the log.
- **Validation** in `issue()` / `ret()`: unknown member, unknown book, book already issued, and returning a book the member does not hold are all rejected with a message.
- **Search** is case-insensitive substring matching on title or author.
- **Popular genre** is a frequency count over `issue` entries in the log.
- Plain functions and dicts instead of classes: for a handful of books and members, this keeps the code short and readable.

## Tech stack

Python 3 standard library only (developed and tested with Python 3.11; nothing version-specific is used).

## How to run

```bash
git clone <repo-url>
cd city-library-management-system
python3 library_management.py
```

There are no third-party dependencies (`requirements.txt` is intentionally empty).

The script runs the scripted demo and exits. To use the interactive menu, uncomment the last line of `library_management.py`:

```python
menu()
```

## Results

Output of the scripted demo (full output in [`sample_output.txt`](sample_output.txt)):

- 5 books and 4 members are registered, then 5 books are issued.
- The rule checks work: issuing an already-issued book, issuing to an unknown member (`M099`) and returning a book the member never borrowed are all rejected.
- Final state: **5 books (1 available, 4 issued), 4 members, 6 logged transactions**; most popular genre **Fiction (2 issues)**.

Interactive menu run, adding a book and listing all books:

![Adding a book and listing all books](screenshots/01_add_book_and_list_books.png)

Issuing a book that is already out is refused:

![Error when issuing an already-issued book](screenshots/04_issue_already_issued_error.png)

More screenshots are in [`screenshots/`](screenshots/). The phone number typed into the member-registration screenshot is blacked out. The original project report (code walkthrough, screenshots and design notes) is in [`docs/project_report.pdf`](docs/project_report.pdf).

## Project structure

```text
library_management.py   all functions, the scripted demo and the interactive menu
sample_output.txt       captured output of `python3 library_management.py`
screenshots/            interactive menu runs
docs/project_report.pdf original write-up (code, screenshots, design decisions and assumptions)
requirements.txt        empty: standard library only
```

## Limitations and next steps

- Data lives in memory only; nothing is saved between runs. A JSON or SQLite file would make it persistent.
- One record per physical copy, no due dates, fines or borrowing limits.
- Global counters and module-level state; a small class or a dataclass per entity would make it easier to test.
- The interactive menu does not validate numeric input (a non-numeric age raises an error).
- No automated tests yet; `issue()` / `ret()` are the obvious first candidates.

## API keys

This project makes no API calls and needs no key. `.env.example` is only the shared placeholder used across my portfolio repos; never commit a real `.env`.

## Context

Built as part of the IIT Madras Professional Certificate in Agentic AI and Applications (Emeritus) coursework (Week 4 graded mini project, part A). The problem statement above is my own summary.
