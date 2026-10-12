"""Операции над списком студентов."""

from typing import Optional

from .models import Student
from .errors import DuplicateStudentError, StudentNotFoundError


def add_student(students: list[Student], new_student: Student) -> None:
    """Добавление студента в список с проверкой уникальности ID."""
    if any(student.id == new_student.id for student in students):
        raise DuplicateStudentError("Студент с таким ID уже существует")
    students.append(new_student)


def remove_student(students: list[Student], student_id: int) -> None:
    """Удаление студента по ID."""
    for student in students:
        if student.id == student_id:
            students.remove(student)
            return
    raise StudentNotFoundError(f"Студент с ID {student_id} не найден")


def update_grades(students: list[Student], student_id: int, grades: list[Optional[int]]) -> None:
    """Обновление оценок студента по ID."""
    for student in students:
        if student.id == student_id:
            student.grades = grades
            return
    raise StudentNotFoundError(f"Студент с ID {student_id} не найден")


def sort_students(
    students: list[Student], sort_by: str = "id", reversed: bool = False
) -> list[Student]:
    """Сортировка по id, name или avg. По умолчанию avg сортируется по убыванию."""
    if sort_by == "name":
        return sorted(students, key=lambda student: student.full_name.casefold(), reverse=reversed)
    if sort_by == "avg":
        # Средний балл по убыванию, затем ФИО по алфавиту.
        result = sorted(students, key=lambda student: student.full_name.casefold())
        result.sort(key=lambda student: student.average, reverse=not reversed)
        return result
    if sort_by == "id":
        return sorted(students, key=lambda student: student.id, reverse=reversed)
    raise ValueError("Параметр сортировки должен быть id, name или avg")


def filter_students(
    students: list[Student], min_average: Optional[float] = None, name_contains: Optional[str] = None
) -> list[Student]:
    """Фильтрация по минимальному среднему баллу и/или части имени."""
    result = students
    if min_average is not None:
        result = [student for student in result if student.average >= min_average]
    if name_contains:
        query = name_contains.casefold()
        result = [student for student in result if query in student.full_name.casefold()]
    return result


def get_group_stats(students: list[Student]) -> dict:
    """Расчет числа студентов, общего среднего, лучшего и худшего студентов."""
    if not students:
        return {"count": 0, "overall_avg": 0.0, "best_student": None, "worst_student": None}
    all_grades = [grade for student in students for grade in student.grades if grade is not None]
    overall_avg = sum(all_grades) / len(all_grades) if all_grades else 0.0
    best_student = max(students, key=lambda student: student.average)
    worst_student = min(students, key=lambda student: student.average)
    return {
        "count": len(students),
        "overall_avg": round(overall_avg, 2),
        "best_student": best_student,
        "worst_student": worst_student,
    }
