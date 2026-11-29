import csv
from typing import Optional
from .models import Student
from .errors import CSVFormatError
from .processing import sort_students


def load_from_csv(file_path: str) -> list[Student]:
    """Чтение списка студентов из CSV-файла."""
    students: list[Student] = []

    try:
        with open(file_path, mode="r", encoding="utf-8", newline="") as file:
            reader = csv.reader(file)
            rows = [row for row in reader if row and any(field.strip() for field in row)]
    except FileNotFoundError:
        raise CSVFormatError(f"Файл '{file_path}' не найден")
    except OSError as e:
        raise CSVFormatError(f"Ошибка при открытии файла '{file_path}': {e}")

    if not rows:
        return students

    # Пропускаем заголовок, если первая ячейка не является числом
    start_index = 0
    if not rows[0][0].strip().isdigit():
        start_index = 1

    for line_num, row in enumerate(rows[start_index:], start=start_index + 1):
        if len(row) < 2:
            raise CSVFormatError(f"Строка {line_num}: должно быть минимум 2 колонки (id, name)")

        try:
            student_id = int(row[0].strip())
            name = row[1].strip()

            grades: list[Optional[int]] = []
            for item in row[2:]:
                item_str = item.strip()
                if item_str == "":
                    grades.append(None)
                else:
                    grades.append(int(item_str))

            students.append(Student(student_id, name, grades))

        except ValueError as e:
            raise CSVFormatError(f"Ошибка парсинга в строке {line_num}: {e}")

    return students


def save_to_csv(file_path: str, students: list[Student], has_header: bool = True) -> None:
    """Сохранение списка студентов в CSV-файл с выравниванием оценок."""
    try:
        with open(file_path, mode="w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)

            # Находим максимальное количество оценок для выравнивания колонок
            max_grades = max((len(s.grades) for s in students), default=0)

            if has_header:
                header = ["id", "name"] + [f"grade{i + 1}" for i in range(max_grades)]
                writer.writerow(header)

            for student in students:
                # Преобразуем None в пустую строку "", а числа в str
                formatted_grades = [
                    "" if g is None else str(g) for g in student.grades
                ]
                # Дополняем пустыми строками до max_grades
                formatted_grades.extend([""] * (max_grades - len(formatted_grades)))

                row = [str(student.id), student.full_name] + formatted_grades
                writer.writerow(row)
    except OSError as e:
        raise CSVFormatError(f"Не удалось сохранить файл '{file_path}': {e}")


def export_top_n(file_path: str, students: list[Student], n: int) -> None:
    """Экспорт ТОП-N студентов по среднему баллу."""
    if n <= 0:
        raise ValueError("N должно быть положительным числом")

    # Сортируем по убыванию avg
    sorted_list = sort_students(students, sort_by="avg")
    top_students = sorted_list[:n]

    try:
        with open(file_path, mode="w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "name", "average", "grades"])

            for student in top_students:
                # Оценки записываем в одной ячейке через пробел (пропуская None)
                grades_str = " ".join(str(g) for g in student.grades if g is not None)
                writer.writerow([
                    str(student.id),
                    student.full_name,
                    f"{student.average:.2f}",
                    grades_str,
                ])
    except OSError as e:
        raise CSVFormatError(f"Не удалось экспортировать ТОП-{n} в '{file_path}': {e}")