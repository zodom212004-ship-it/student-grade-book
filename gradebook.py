"""gradebook.py: students, courses and the grade book that holds them, saved as JSON.

Done for you: the grading table, GradeBook's lookups and its save() and load().
Yours: TODO 1 to TODO 5 here, and TODO 6 in test_gradebook.py. Run "python check.py" after each one.
"""
from __future__ import annotations

import json
from pathlib import Path

# The grading table: the lowest average for each grade, highest first. An average of 79.99 is an A, not an
# A+. This is an example table: change it to your college's own if you like, and the grades follow.
GRADE_TABLE = [
    (90, 'A+', 'Outstanding'),
    (80, 'A', 'Excellent'),
    (70, 'B', 'Very good'),
    (60, 'C', 'Good'),
    (50, 'D', 'Fair'),
    (40, 'E', 'Pass'),
    (0, 'F', 'Not yet passed'),
]
MAX_MARK = 100


# ------------------------------------------------------------------------------ TODO 1: grades
def grade_for(average: float) -> str:
    """An average from 0 to 100 -> its grade from GRADE_TABLE: 90 -> 'A+', 89.5 -> 'A', 39.99 -> 'F'.
    An average below 0 or above 100 raises ValueError."""
    if not 0 <= average <= 100:
        raise ValueError(f'an average must be from 0 to 100, not {average}')
    for lowest, grade, _ in GRADE_TABLE:
        if average >= lowest:
            return grade


class Student:
    """One student: a roll number, a name and one mark per course, kept as {course code: mark}."""

    def __init__(self, roll_no: str, name: str):
        self.roll_no = roll_no
        self.name = name
        self.marks: dict[str, float] = {}

    def __repr__(self):
        return f'Student({self.roll_no!r}, {self.name!r})'

    # -------------------------------------------------------------------------- TODO 2: adding a mark
    def add_mark(self, course_code: str, mark: float):
        """Record the mark for a course (a later mark for the same course replaces the earlier one).
        The mark must be a number (int or float, but not True or False) from 0 to MAX_MARK:
        anything else raises ValueError, and the marks stay as they were."""
        if isinstance(mark, bool) or not isinstance(mark, (int, float)):
            raise ValueError(f'a mark must be a number, not {mark!r}')
        if not 0 <= mark <= MAX_MARK:
            raise ValueError(f'a mark must be from 0 to {MAX_MARK}, not {mark}')
        self.marks[course_code] = mark

    # -------------------------------------------------------------------------- TODO 3: average and grade
    def average(self) -> float | None:
        """The average of all this student's marks, rounded to 2 decimal places; None if there are none."""
        if not self.marks:
            return None
        return round(sum(self.marks.values()) / len(self.marks), 2)

    def grade(self) -> str | None:
        """The grade for this student's average, from grade_for(); None if there are no marks yet."""
        average = self.average()
        if average is None:
            return None
        return grade_for(average)

    # -------------------------------------------------------------------------- TODO 5: to and from JSON
    def to_dict(self) -> dict:
        """{'roll_no': 'R01', 'name': 'Aarav Mehta', 'marks': {'MATH': 88, ...}}: only lists, dicts,
        text and numbers, which is all json.dump() can write."""
        return {'roll_no': self.roll_no, 'name': self.name, 'marks': dict(self.marks)}

    @classmethod
    def from_dict(cls, data: dict) -> Student:
        """The opposite of to_dict(): a new Student with the same roll number, name and marks. Each mark
        goes through add_mark(), so a bad mark in a file is refused too."""
        student = cls(data['roll_no'], data['name'])
        for course_code, mark in data['marks'].items():
            student.add_mark(course_code, mark)
        return student


class Course:
    """One course: a code, a title and the students enrolled in it, in the order they were enrolled."""

    def __init__(self, code: str, title: str):
        self.code = code
        self.title = title
        self.students: list[Student] = []

    def __repr__(self):
        return f'Course({self.code!r}, {self.title!r})'

    # -------------------------------------------------------------------------- TODO 4: the course
    def enrol(self, student: Student):
        """Add a student to the course. Enrolling the same roll number twice raises ValueError."""
        for other in self.students:
            if other.roll_no == student.roll_no:
                raise ValueError(f'{student.roll_no} is already enrolled in {self.code}')
        self.students.append(student)

    def add_mark(self, roll_no: str, mark: float):
        """Record a mark for an enrolled student, as the student's mark for this course's code.
        A roll number that is not enrolled raises ValueError."""
        for student in self.students:
            if student.roll_no == roll_no:
                student.add_mark(self.code, mark)
                return
        raise ValueError(f'{roll_no} is not enrolled in {self.code}')

    def average(self) -> float | None:
        """The average mark in this course, over the enrolled students who have a mark for it (a student
        who was absent has none), rounded to 2 decimal places; None if nobody has a mark yet."""
        marks = [s.marks[self.code] for s in self.students if self.code in s.marks]
        if not marks:
            return None
        return round(sum(marks) / len(marks), 2)

    def to_dict(self) -> dict:
        """{'code': 'MATH', 'title': 'Mathematics', 'roll_nos': ['R01', 'R02', ...]}: the students are
        saved by roll number, because each student's own details are saved once, in the students list."""
        return {'code': self.code, 'title': self.title,
                'roll_nos': [s.roll_no for s in self.students]}


class GradeBook:
    """Every student and every course, and the file they are saved in. Done for you."""

    def __init__(self, name: str = 'Grade book'):
        self.name = name
        self.students: dict[str, Student] = {}         # roll number -> Student
        self.courses: dict[str, Course] = {}           # course code -> Course

    def add_student(self, student: Student) -> Student:
        if student.roll_no in self.students:
            raise ValueError(f'there is already a student with roll number {student.roll_no}')
        self.students[student.roll_no] = student
        return student

    def add_course(self, course: Course) -> Course:
        if course.code in self.courses:
            raise ValueError(f'there is already a course with code {course.code}')
        self.courses[course.code] = course
        return course

    def to_dict(self) -> dict:
        return {'name': self.name,
                'students': [s.to_dict() for s in self.students.values()],
                'courses': [c.to_dict() for c in self.courses.values()]}

    @classmethod
    def from_dict(cls, data: dict) -> GradeBook:
        book = cls(data.get('name', 'Grade book'))
        for item in data['students']:
            book.add_student(Student.from_dict(item))
        for item in data['courses']:
            course = book.add_course(Course(item['code'], item['title']))
            for roll_no in item['roll_nos']:
                if roll_no not in book.students:
                    raise ValueError(f'{item["code"]} lists {roll_no}, who is not in the students list')
                course.enrol(book.students[roll_no])
        return book

    def save(self, path: Path):
        """Write the grade book as JSON: indent=2 keeps it readable, and a review on GitHub shows exactly
        which marks changed."""
        Path(path).write_text(json.dumps(self.to_dict(), indent=2) + '\n', encoding='utf-8')

    @classmethod
    def load(cls, path: Path) -> GradeBook:
        return cls.from_dict(json.loads(Path(path).read_text(encoding='utf-8')))
