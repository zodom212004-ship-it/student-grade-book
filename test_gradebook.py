"""test_gradebook.py: unit tests for gradebook.py, with Python's own unittest module.

    python -m unittest -v

Two tests are written for you as examples. TODO 6: write at least five more, one idea per test. Good tests
check the edges (exactly 90, a mark of 101), the errors (assertRaises) and saving then loading.
"""
import tempfile
import unittest
from pathlib import Path

from gradebook import Course, GradeBook, Student, grade_for


class GradeTests(unittest.TestCase):

    def test_90_is_a_plus(self):
        self.assertEqual(grade_for(90), 'A+')

    def test_average_of_three(self):
        student = Student('R01', 'Test Student')
        for code, mark in [('DS', 80), ('DB', 90), ('OS', 85)]:
            student.add_mark(code, mark)
        self.assertEqual(student.average(), 85.0)

    # TODO 6: your tests go below, each in a method whose name starts with test_

    def test_just_under_90_is_a(self):
        self.assertEqual(grade_for(89.99), 'A')

    def test_average_over_100_is_refused(self):
        with self.assertRaises(ValueError):
            grade_for(100.5)

    def test_mark_of_101_is_refused_and_not_kept(self):
        student = Student('R01', 'Test Student')
        with self.assertRaises(ValueError):
            student.add_mark('DS', 101)
        self.assertEqual(student.marks, {})

    def test_no_marks_means_no_average(self):
        student = Student('R01', 'Test Student')
        self.assertIsNone(student.average())
        self.assertIsNone(student.grade())

    def test_course_average_skips_missing_mark(self):
        course = Course('DB', 'Databases')
        for roll_no in ['R01', 'R02', 'R03']:
            course.enrol(Student(roll_no, 'Test Student'))
        course.add_mark('R01', 60)
        course.add_mark('R02', 80)
        self.assertEqual(course.average(), 70.0)

    def test_save_then_load_keeps_everything(self):
        book = GradeBook('Test book')
        student = book.add_student(Student('R01', 'Test Student'))
        course = book.add_course(Course('DS', 'Data Structures'))
        course.enrol(student)
        course.add_mark('R01', 77.5)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'book.json'
            book.save(path)
            loaded = GradeBook.load(path)
        self.assertEqual(loaded.to_dict(), book.to_dict())


if __name__ == '__main__':
    unittest.main()
