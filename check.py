"""check.py: checks your code the way a reviewer would.

    python check.py

Each line says PASS or FAIL, and a FAIL line says what came back instead. It loads your files fresh every
time, so run it after each TODO. Checks that write files work in a temporary copy of the practice data,
so your own files stay as they are. You do not need to change this file.
"""
from __future__ import annotations

import builtins
import contextlib
import getpass
import importlib
import io
import os
import re
import shutil
import sys
import tempfile
import threading
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True          # no __pycache__ folders from the checks
OUT = sys.stdout                         # the terminal: your code's own prints are hidden during a check
LIMIT = 30                               # seconds one check may take
CHECKS: list[tuple[str, object]] = []
results: list[bool] = []


def no_typing(*args, **kwargs):
    raise EOFError('check.py cannot type into input() or getpass(): call them only inside main()')


builtins.input = no_typing
getpass.getpass = no_typing


class Skip(Exception):
    pass


class TooSlow(Exception):
    """A check ran past LIMIT (not Python's TimeoutError, which your own code may raise)."""


def check(name: str):
    """Register a check. Checks run in the order they are written."""
    def register(fn):
        CHECKS.append((name, fn))
        return fn
    return register


def expect(condition, message: str):
    if not condition:
        raise AssertionError(message)


def needs(value, what: str):
    if value is None:
        raise Skip(f'skipped: {what} did not work, so this cannot be tested yet')
    return value


def load(name: str):
    """Import one of your files fresh, so every check sees your latest code."""
    for loaded in [m for m in sys.modules if m == name or m.startswith(name + '.')]:
        del sys.modules[loaded]
    importlib.invalidate_caches()
    return importlib.import_module(name)


def workdir() -> Path:
    """A fresh temporary folder with a copy of data/, for checks that write files."""
    folder = Path(tempfile.mkdtemp(prefix='check-'))
    if (HERE / 'data').is_dir():
        shutil.copytree(HERE / 'data', folder / 'data')
    return folder


def short(value, size: int = 70) -> str:
    text = repr(value)
    return text if len(text) <= size else text[:size - 3] + '...'


def not_installed(err: BaseException) -> bool:
    """True when err is a missing package that requirements.txt lists (so pip install is the fix)."""
    path = HERE / 'requirements.txt'
    if not isinstance(err, ModuleNotFoundError) or not err.name or not path.exists():
        return False
    listed = {re.split(r'[<>=!~;\[\s]', line.strip(), maxsplit=1)[0].lower().replace('-', '_')
              for line in path.read_text(encoding='utf-8').splitlines() if line.strip() and line[0] != '#'}
    return err.name.split('.')[0].lower() in listed


def explain(err: BaseException) -> str:
    if isinstance(err, NotImplementedError):
        return f'not written yet: {err}' if str(err) else 'not written yet'
    if isinstance(err, (AssertionError, Skip, TooSlow)):
        return str(err)
    if not_installed(err):
        return f'{err}: turn on .venv, then run pip install -r requirements.txt'
    if isinstance(err, SyntaxError) and err.filename:
        return f'SyntaxError: {err.msg} ({Path(err.filename).name}, line {err.lineno})'
    frames = [f for f in traceback.extract_tb(err.__traceback__)
              if Path(f.filename).resolve().parent == HERE and Path(f.filename).name != 'check.py']
    where = f' ({Path(frames[-1].filename).name}, line {frames[-1].lineno})' if frames else ''
    return f'{type(err).__name__}: {err}{where}'


def run_one(fn) -> BaseException | None:
    """Run one check with a time limit."""
    outcome: list[BaseException | None] = []

    def target():
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fn()
            outcome.append(None)
        except BaseException as err:  # noqa: BLE001  (a check reports every kind of error)
            outcome.append(err)

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(LIMIT)
    if worker.is_alive():
        return TooSlow(f'still running after {LIMIT} seconds: look for a loop that never ends')
    return outcome[0]


def say(text: str = ''):
    OUT.write(text + '\n')


# ---------------------------------------------------------------- the checks for this task
# The checks for Task 3: the grade book. They test your classes in gradebook.py with marks worked out by
# hand, load the practice class, save it in a temporary folder, and run your own unit tests.
import io
import json
import unittest

CLASS_FILE = 'class-bsc-cs-sem3.json'


def g():
    return load('gradebook')


def raises(fn, *args, word=''):
    try:
        got = fn(*args)
    except ValueError as err:
        expect(word in str(err), f'the ValueError message should mention {word!r}, got {str(err)!r}')
        return
    raise AssertionError(f'{getattr(fn, "__name__", "it")}{args} should raise ValueError, but returned '
                         f'{short(got)}')


def practice_book():
    return g().GradeBook.load(HERE / 'data' / CLASS_FILE)


@check('The practice class is there: 12 students and 4 courses in valid JSON')
def _():
    data = json.loads((HERE / 'data' / CLASS_FILE).read_text(encoding='utf-8'))
    expect(len(data['students']) == 12 and len(data['courses']) == 4, 'use the class file that came with the kit')


@check('GradeBook adds students and courses, and refuses the same roll number twice (done for you)')
def _():
    m = g()
    book = m.GradeBook('Check')
    book.add_student(m.Student('R01', 'One'))
    raises(book.add_student, m.Student('R01', 'Again'), word='R01')
    expect(list(book.students) == ['R01'], 'the grade book should keep the first student only')


@check('TODO 1: grade_for() gives the grade of the band an average falls in')
def _():
    m = g()
    for average, want in [(100, 'A+'), (90, 'A+'), (89.99, 'A'), (80, 'A'), (79.88, 'B'), (70, 'B'), (65.33, 'C'),
                          (50, 'D'), (41.5, 'E'), (40, 'E'), (39.99, 'F'), (0, 'F')]:
        got = m.grade_for(average)
        expect(got == want, f'grade_for({average}) should be {want!r}, got {short(got)}')


@check('TODO 1: grade_for() refuses an average below 0 or above 100')
def _():
    m = g()
    raises(m.grade_for, -1)
    raises(m.grade_for, 100.01)


@check('TODO 2: add_mark() records a mark, and a later mark replaces it')
def _():
    s = g().Student('R01', 'Test')
    s.add_mark('DS', 70)
    s.add_mark('DB', 82.5)
    s.add_mark('DS', 75)
    expect(s.marks == {'DS': 75, 'DB': 82.5}, f'expected marks DS 75 and DB 82.5, got {short(s.marks)}')


@check('TODO 2: add_mark() refuses marks outside 0 to 100, text and True, and keeps the marks as they were')
def _():
    s = g().Student('R01', 'Test')
    s.add_mark('DS', 0)
    s.add_mark('DB', 100)
    for bad in (-5, 100.5, '90', None, True):
        raises(s.add_mark, 'OS', bad)
    expect(s.marks == {'DS': 0, 'DB': 100}, f'a refused mark must not be kept: marks are now {short(s.marks)}')


@check('TODO 3: average() and grade() for one student, and None before any marks')
def _():
    s = g().Student('R10', 'Test')
    expect(s.average() is None and s.grade() is None, 'a student with no marks should have average() and '
           'grade() None')
    for code, mark in [('DS', 79.5), ('DB', 84), ('OS', 76), ('DM', 80)]:
        s.add_mark(code, mark)
    expect(s.average() == 79.88, f'79.5, 84, 76 and 80 average 79.875, rounded to 79.88; got {short(s.average())}')
    expect(s.grade() == 'B', f'79.88 is a B (an A needs 80), got {short(s.grade())}')


@check('TODO 4: a course enrols students once, records marks and works out its average')
def _():
    m = g()
    course = m.Course('DB', 'Databases')
    a, b, c = m.Student('R1', 'A'), m.Student('R2', 'B'), m.Student('R3', 'C')
    for s in (a, b, c):
        course.enrol(s)
    raises(course.enrol, m.Student('R2', 'B again'), word='R2')
    expect(course.average() is None, 'with no marks yet, average() should be None')
    course.add_mark('R1', 70)
    course.add_mark('R2', 81)
    expect(a.marks == {'DB': 70}, f"add_mark('R1', 70) should give R1 the mark 70 for DB, got {short(a.marks)}")
    expect(course.average() == 75.5, f'R1 70 and R2 81 (R3 has no mark yet) average 75.5, got '
           f'{short(course.average())}')
    raises(course.add_mark, 'R9', 50, word='R9')


@check('TODO 4 and 5: the practice class loads with the right averages and grades')
def _():
    book = practice_book()
    s = book.students
    for roll, avg, grade in [('R02', 95.25, 'A+'), ('R07', 65.33, 'C'), ('R10', 79.88, 'B'), ('R05', 39.5, 'F'),
                             ('R12', None, None)]:
        expect(s[roll].average() == avg and s[roll].grade() == grade, f'{roll}: expected average {avg} and '
               f'grade {grade}, got {short(s[roll].average())} and {short(s[roll].grade())}')
    want = {'DS': 68.41, 'DB': 70.3, 'OS': 69.91, 'DM': 68.11}
    got = {code: c.average() for code, c in book.courses.items()}
    expect(got == want, f'course averages should be {want}, got {short(got, 150)}')


@check('TODO 5: to_dict() gives plain dictionaries that json.dumps() can write')
def _():
    m = g()
    s = m.Student('R01', 'Test')
    s.add_mark('DS', 88)
    expect(s.to_dict() == {'roll_no': 'R01', 'name': 'Test', 'marks': {'DS': 88}}, 'Student.to_dict() should give '
           f"roll_no, name and marks, got {short(s.to_dict(), 120)}")
    c = m.Course('DS', 'Data Structures')
    c.enrol(s)
    expect(c.to_dict() == {'code': 'DS', 'title': 'Data Structures', 'roll_nos': ['R01']}, 'Course.to_dict() '
           f'should give code, title and roll_nos, got {short(c.to_dict(), 120)}')
    json.dumps(s.to_dict())


@check('TODO 5: saving and loading again gives the same grade book, and refuses a bad mark in the file')
def _():
    m = g()
    book = practice_book()
    book.courses['DB'].add_mark('R07', 64)
    path = workdir() / 'saved.json'
    book.save(path)
    again = m.GradeBook.load(path)
    expect(again.to_dict() == book.to_dict(), 'the loaded grade book should be the same as the saved one')
    expect(again.students['R07'].marks.get('DB') == 64, 'the new mark (R07, DB, 64) should survive saving and '
           'loading')
    data = json.loads(path.read_text(encoding='utf-8'))
    data['students'][0]['marks']['DS'] = 120
    path.write_text(json.dumps(data), encoding='utf-8')
    raises(m.GradeBook.load, path)


@check('TODO 6: test_gradebook.py has at least 7 tests (the 2 examples and 5 of your own), and all pass')
def _():
    g()
    tests = load('test_gradebook')
    suite = unittest.defaultTestLoader.loadTestsFromModule(tests)
    count = suite.countTestCases()
    expect(count >= 7, f'found {count} tests: write at least 5 more methods whose names start with test_')
    result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    broken = [str(t).split()[0] for t, _ in result.failures + result.errors]
    expect(result.wasSuccessful(), f'{len(broken)} of your tests did not pass: {", ".join(broken)}. Run python -m '
           'unittest -v to see why')


@check('TODO 6: at least one of your tests checks an error with assertRaises')
def _():
    text = (HERE / 'test_gradebook.py').read_text(encoding='utf-8')
    expect('assertRaises(' in text, 'add a test that uses "with self.assertRaises(ValueError):" around a call '
           'that should fail, such as a mark of 101')

# ---------------------------------------------------------------- run them
if __name__ == '__main__':
    say('Checking your code\n')
    for name, fn in CHECKS:
        err = run_one(fn)
        results.append(err is None)
        say(f'  {"PASS" if err is None else "FAIL"}  {name}')
        if err is not None:
            say(f'        {explain(err)}')
    passed = sum(results)
    say(f'\n{passed} of {len(results)} checks passed.')
    if passed == len(results):
        say('Your code does everything the checker tests. Now work through the test plan in the guide.')
    OUT.flush()
    os._exit(0 if passed == len(results) else 1)
