"""Чтение и запись CSV-файлов."""

import csv
from typing import Optional

from .errors import CSVFormatError, DuplicateStudentError
from .models import Student
from .processing import sort_students


def load_from_csv(file_path: str) -> list[Student]:
    """Загрузка студентов из CSV с заголовком или без него."""
    try:
        with open(file_path, mode="r", encoding="utf-8", newline="") as file:
            rows = [(line_num, row) for line_num, row in enumerate(csv.reader(file), start=1)
                    if row and any(field.strip() for field in row)]
    except FileNotFoundError as exc:
        raise CSVFormatError(f"Файл '{file_path}' не найден") from exc
    except (OSError, csv.Error) as exc:
        raise CSVFormatError(f"Ошибка при чтении файла '{file_path}': {exc}") from exc

    if not rows:
        return []
    first_row = rows[0][1]
    start = 0 if first_row[0].strip().isdigit() else 1
    students: list[Student] = []
    seen_ids: set[int] = set()
    for line_num, row in rows[start:]:
        if len(row) < 2:
            raise CSVFormatError(f"Строка {line_num}: нужны колонки id и name")
        try:
            student_id = int(row[0].strip())
            name = row[1].strip()
            grades: list[Optional[int]] = []
            for cell in row[2:]:
                value = cell.strip()
                grades.append(None if value == "" else int(value))
            student = Student(student_id, name, grades)
        except (ValueError, TypeError) as exc:
            raise CSVFormatError(f"Ошибка данных в строке {line_num}: {exc}") from exc
        if student.id in seen_ids:
            raise CSVFormatError(f"Строка {line_num}: повторяется ID {student.id}")
        seen_ids.add(student.id)
        students.append(student)
    return students


def save_to_csv(file_path: str, students: list[Student], has_header: bool = True) -> None:
    """Сохранение студентов в CSV с выравниванием количества колонок оценок."""
    try:
        with open(file_path, mode="w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            max_grades = max((len(student.grades) for student in students), default=0)
            if has_header:
                writer.writerow(["id", "name"] + [f"grade{i + 1}" for i in range(max_grades)])
            for student in students:
                grades = ["" if grade is None else str(grade) for grade in student.grades]
                grades.extend([""] * (max_grades - len(grades)))
                writer.writerow([student.id, student.full_name, *grades])
    except (OSError, csv.Error) as exc:
        raise CSVFormatError(f"Не удалось сохранить файл '{file_path}': {exc}") from exc


def export_top_n(file_path: str, students: list[Student], n: int) -> None:
    """Экспорт ТОП-N студентов: id, name, average, grades."""
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("N должно быть положительным целым числом")
    top_students = sort_students(students, sort_by="avg")[:n]
    try:
        with open(file_path, mode="w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "name", "average", "grades"])
            for student in top_students:
                grades = " ".join(str(grade) for grade in student.grades if grade is not None)
                writer.writerow([student.id, student.full_name, f"{student.average:.2f}", grades])
    except (OSError, csv.Error) as exc:
        raise CSVFormatError(f"Не удалось экспортировать ТОП-{n} в '{file_path}': {exc}") from exc
