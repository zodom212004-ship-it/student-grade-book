"""report.py: print a grade book as a report, or record a mark. Done for you: the work is in gradebook.py.

    python report.py data/class-bsc-cs-sem3.json                    the whole class, with course averages
    python report.py data/class-bsc-cs-sem3.json --student R07      one student's report card
    python report.py data/class-bsc-cs-sem3.json --add R07 DB 64    record a mark, then save the file
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from gradebook import GRADE_TABLE, GradeBook


def mark(value) -> str:
    return '-' if value is None else f'{value:g}'          # 88, 79.5


def average(value) -> str:
    return '-' if value is None else f'{value:.2f}'        # 88.50, 75.00


def class_report(book: GradeBook):
    codes = list(book.courses)
    width = max(len(s.name) for s in book.students.values())
    print(f'{book.name}: {len(book.students)} students, {len(codes)} courses\n')
    print(f'{"Roll":<5} {"Name":<{width}} ' + ' '.join(f'{c:>5}' for c in codes) + '  Average  Grade')
    for s in book.students.values():
        marks = ' '.join(f'{mark(s.marks.get(c)):>5}' if s in book.courses[c].students else f'{"":>5}'
                         for c in codes)
        print(f'{s.roll_no:<5} {s.name:<{width}} {marks}  {average(s.average()):>7}  {s.grade() or "-"}')
    averages = ' '.join(f'{average(book.courses[c].average()):>5}' for c in codes)
    print(f'{"":<5} {"Course average":<{width}} {averages}')
    print()
    for code, course in book.courses.items():
        marked = [s for s in course.students if code in s.marks]
        best = max(marked, key=lambda s: s.marks[code], default=None)
        missing = len(course.students) - len(marked)
        top = f'top {best.name} ({mark(best.marks[code])})' if best else 'no marks yet'
        print(f'  {code:<3} {course.title:<22} {top}' + (f', {missing} without a mark' if missing else ''))
    grades = Counter(s.grade() for s in book.students.values() if s.grade())
    print('\nGrades: ' + ', '.join(f'{g} {grades[g]}' for _, g, _ in GRADE_TABLE if grades[g]))


def student_card(book: GradeBook, roll_no: str):
    student = book.students.get(roll_no)
    if student is None:
        raise SystemExit(f'There is no student with roll number {roll_no}.')
    print(f'Report card: {student.name} ({student.roll_no})')
    for code, course in book.courses.items():
        if student in course.students:
            print(f'  {course.title:<22} {mark(student.marks.get(code)):>6}')
    print(f'  {"Average":<22} {average(student.average()):>6}   grade {student.grade() or "-"}')


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description='Report on a grade book saved as JSON.')
    parser.add_argument('file', help='the grade book, such as data/class-bsc-cs-sem3.json')
    parser.add_argument('--student', metavar='ROLL', help="show one student's report card")
    parser.add_argument('--add', nargs=3, metavar=('ROLL', 'COURSE', 'MARK'), help='record a mark and save')
    args = parser.parse_args(argv)
    path = Path(args.file)
    book = GradeBook.load(path)
    if args.add:
        roll_no, code, mark = args.add
        if code not in book.courses:
            raise SystemExit(f'There is no course with code {code}: use one of {", ".join(book.courses)}.')
        try:
            book.courses[code].add_mark(roll_no, float(mark))
        except ValueError as err:
            raise SystemExit(f'Not saved: {err}.')
        book.save(path)
        print(f'Saved {mark} for {roll_no} in {code} to {path.as_posix()}.')
    if args.student:
        student_card(book, args.student)
    elif not args.add:
        class_report(book)


if __name__ == '__main__':
    main()
