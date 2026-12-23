# Grade Book

A grade book built with Python classes: students and courses with methods to add marks, averages turned into grades with a clear table, everything saved as JSON, and unit tests.

**Built for:** Workora Python Development, Task 3 (Student Grade Book with Classes)

![The tool running in a terminal](screenshot.png)

## What it does

- Student and Course classes with methods to add marks and work out averages
- A grading table that turns an average into a grade, A+ to F
- Marks outside 0 to 100, text and duplicates are refused with a clear message
- Saves and loads the whole grade book as readable JSON
- A class report with course averages and the top student in each course
- Unit tests with unittest, including the edge cases and the errors

## Run it

1. Install Python 3.10 or newer.
2. Show the practice class: `python report.py data/class-bsc-cs-sem3.json`.
3. One report card: `python report.py data/class-bsc-cs-sem3.json --student R07`.
4. Record a mark: `python report.py data/class-bsc-cs-sem3.json --add R07 DB 64`.
5. Run the unit tests: `python -m unittest -v`.
6. Run the checks: `python check.py`.

## How I checked it

- `python check.py` passes all 13 checks and all 8 unit tests pass.
- By hand: added a mark for R07 and checked the report card, and tried a mark of 101 and an unknown roll number (both refused).

## The classes

- **Student**: holds a roll number, name and marks. It adds a mark, works out the average and grade, and converts to and from a dictionary.
- **Course**: holds a code, title and enrolled students. It enrols students, records marks, works out the course average and converts to a dictionary.
- **GradeBook**: holds all students and courses. It adds them (refusing duplicates) and saves and loads them as JSON.

## Grading table

| Grade | Lowest average |
|---|---|
| A+ | 90 |
| A | 80 |
| B | 70 |
| C | 60 |
| D | 50 |
| E | 40 |
| F | 0 |

## Tests

Run `python -m unittest -v`. My tests check that:

- 89.99 is an A, not an A+
- an average over 100 is refused
- a mark of 101 is refused and not kept
- a student with no marks has no average or grade
- a missing mark is skipped in the course average
- saving then loading keeps everything

![Unit tests passing](screenshot-tests.png)

## What this project taught me

I learned how Python classes keep data and rules together, so marks are checked in one place. Saving objects to JSON with to_dict() and from_dict() was new for me. Next, I would like to add a weighted average using course credits.