import pytest
from lab.models import Student
from lab.errors import DuplicateStudentError, StudentNotFoundError
from lab.processing import add_student, remove_student, update_grades, sort_students, get_group_stats

def test_add_student_success():
    students = []
    s = Student(1, "Иван Иванов", [90])
    add_student(students, s)
    assert len(students) == 1


def test_add_duplicate_student_raises():
    s1 = Student(1, "Иван Иванов", [])
    s2 = Student(1, "Петр Петров", [])
    students = [s1]
    with pytest.raises(DuplicateStudentError):
        add_student(students, s2)


def test_remove_student_success():
    s = Student(1, "Иван Иванов", [])
    students = [s]
    remove_student(students, 1)
    assert len(students) == 0


def test_remove_student_not_found():
    students = []
    with pytest.raises(StudentNotFoundError):
        remove_student(students, 99)


def test_sort_students_by_avg():
    s1 = Student(1, "Иван", [60])  # avg = 60
    s2 = Student(2, "Анна", [90])  # avg = 90
    sorted_list = sort_students([s1, s2], sort_by="avg")
    assert sorted_list[0].id == 2  # Сначала должен идти студент с большим средним