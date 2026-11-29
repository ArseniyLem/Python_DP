from .models import Student
from .errors import DuplicateStudentError, StudentNotFoundError

def add_student(students: list[Student], new_student: Student) -> None:
    """Добавление студента в список."""
    for student in students:
        if student.id == new_student.id:
            raise DuplicateStudentError("Student with this ID already exists")
    students.append(new_student)

def remove_student(students: list[Student], student_id: int) -> None:
    """Удаление студента по ID."""
    for student in students:
        if student.id == student_id:
            students.remove(student)
            return
    raise StudentNotFoundError(f"Student with ID {student_id} does not exist")

def update_grades(students: list[Student], student_id: int, grades: list[int | None]) -> None:
    """Обновление оценок студента по ID."""
    student_found = None
    for student in students:
        if student_id == student.id:
            student_found = student
            break
    if student_found is None:
        raise StudentNotFoundError(f"Student with ID {student_id} does not exist")
    student_found.grades = grades

def sort_students( students: list[Student], sort_by: str = "id", reverse: bool=False) -> list[Student]:
    """Сортировка списка студентов по id, name или avg."""
    if sort_by == "name":
        sorted_students = sorted(students, key=lambda x: x.full_name.casefold(), reverse=reverse)
    elif sort_by == "avg":
        sorted_students = sorted(students, key=lambda s: (-s.average, s.full_name.casefold()), reverse=reverse)
    elif sort_by == "id":
        sorted_students = sorted(students, key=lambda x: x.id, reverse=reverse)
    else:
        raise ValueError("Sort parametr does not exist")
    return sorted_students

def filter_students_by_average( students: list[Student], min_average: float ) -> list[Student]:
    """Возвращает студентов со средним баллом не ниже заданного."""
    return [
        student
        for student in students
        if student.average >= min_average
    ]

def get_student_statistics(student: Student) -> dict:
    """Возвращает статистику отдельного студента."""
    grades = [
        grade
        for grade in student.grades
        if grade is not None
    ]

    return {
        "id": student.id,
        "name": student.full_name,
        "average": student.average,
        "grades_count": len(grades),
        "min_grade": min(grades) if grades else None,
        "max_grade": max(grades) if grades else None,
    }

def get_group_stats(students: list[Student]) -> dict:
    """Расчет статистики по группе студентов."""
    if not students:
        return {
            "count": 0,
            "overall_avg": 0.0,
            "best_student": None,
            "worst_student": None,
        }

    # Сбор всех существующих оценок для общего среднего
    all_grades = [g for student in students for g in student.grades if g is not None]
    overall_avg = sum(all_grades) / len(all_grades) if all_grades else 0.0

    best_student = max(students, key=lambda s: s.average)
    worst_student = min(students, key=lambda s: s.average)

    return {
        "count": len(students),
        "overall_avg": round(overall_avg, 2),
        "best_student": best_student,
        "worst_student": worst_student,
    }

