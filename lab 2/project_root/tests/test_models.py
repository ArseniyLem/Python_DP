import pytest
from lab.models import Student
from lab.errors import DuplicateStudentError, StudentNotFoundError
from lab.processing import add_student, remove_student, update_grades, sort_students, get_group_stats


# --- Тесты модели Student ---

def test_student_creation_valid():
    s = Student(1, "Иван Иванов", [80, 90, None])
    assert s.id == 1
    assert s.full_name == "Иван Иванов"
    assert s.grades == [80, 90, None]


def test_student_average_calculation():
    s = Student(1, "Иван Иванов", [100, 80, None])
    assert s.average == 90.0

    s_empty = Student(2, "Петр Петров", [None, None])
    assert s_empty.average == 0.0


def test_student_invalid_id():
    with pytest.raises(ValueError):
        Student(-1, "Иван Иванов", [])


def test_student_invalid_grades():
    with pytest.raises(ValueError):
        Student(1, "Иван Иванов", [150])  # Оценка > 100