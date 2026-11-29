"""Консольный интерфейс приложения."""

from typing import Optional

from .errors import StudentAppError
from .io_utils import export_top_n, load_from_csv, save_to_csv
from .models import Student
from .processing import add_student, get_group_stats, remove_student, sort_students, update_grades


def _read_grades(raw: str) -> list[Optional[int]]:
    """Преобразует оценки из строки, разделенной пробелами; '-' означает пропуск."""
    if not raw.strip():
        return []
    grades: list[Optional[int]] = []
    for item in raw.replace(",", " ").split():
        if item == "-":
            grades.append(None)
        else:
            try:
                grades.append(int(item))
            except ValueError as exc:
                raise ValueError(f"Некорректная оценка: {item!r}") from exc
    # Используем модель для единой проверки диапазона и типов.
    Student(1, "Проверка", grades)
    return grades


def _print_students(students: list[Student]) -> None:
    if not students:
        print("Список студентов пуст.")
        return
    print("ID | ФИО | Оценки | Средний балл")
    for student in students:
        grades = ", ".join("—" if grade is None else str(grade) for grade in student.grades)
        print(f"{student.id} | {student.full_name} | {grades or '—'} | {student.average:.2f}")


def main() -> None:
    """Запускает интерактивное меню; ошибки ввода не завершают приложение."""
    students: list[Student] = []
    # Frontend reads this CSV, so every successful mutation is persisted immediately.
    active_csv_path = "data/students.csv"
    try:
        students = load_from_csv(active_csv_path)
        print(f"Автоматически загружено студентов: {len(students)} ({active_csv_path})")
    except StudentAppError as exc:
        print(f"Не удалось загрузить {active_csv_path}: {exc}")
    print("Управление студентами и оценками")
    menu = (
        "\n1. Загрузить из CSV\n2. Сохранить в CSV\n3. Показать всех студентов"
        "\n4. Добавить студента\n5. Удалить студента по ID\n6. Обновить оценки"
        "\n7. Статистика группы\n8. Экспорт ТОП-N в CSV\n9. Сортировка и показ"
        "\n0. Выход"
    )
    
    # Cached results are reused until student data changes.
    stats_cache = None
    sorted_cache = {}

    def invalidate_cache():
        nonlocal stats_cache
        stats_cache = None
        sorted_cache.clear()

    def save_dataset(path):
        save_to_csv(path, students)
        if path != "data/students.csv":
            save_to_csv("data/students.csv", students)

    def load_students():
        nonlocal students, active_csv_path
        path = input("Путь к CSV [data/students.csv]: ").strip() or "data/students.csv"
        loaded = load_from_csv(path)
        students, active_csv_path = loaded, path
        if path != "data/students.csv":
            save_to_csv("data/students.csv", students)
        invalidate_cache()
        print(f"Загружено студентов: {len(students)}")

    def save_students():
        nonlocal active_csv_path
        path = input("Путь для сохранения [data/students.csv]: ").strip() or "data/students.csv"
        save_dataset(path)
        active_csv_path = path
        print(f"Сохранено студентов: {len(students)}")

    def add():
        student_id = int(input("ID: ").strip())
        name = input("ФИО: ").strip()
        grades = _read_grades(input("Оценки через пробел (пусто — нет оценок, '-' — пропуск): "))
        add_student(students, Student(student_id, name, grades))
        invalidate_cache()
        save_dataset(active_csv_path)
        print(f"Студент добавлен. Изменения сохранены в {active_csv_path}.")

    def remove():
        remove_student(students, int(input("ID студента: ").strip()))
        invalidate_cache()
        save_dataset(active_csv_path)
        print(f"Студент удален. Изменения сохранены в {active_csv_path}.")

    def update():
        student_id = int(input("ID студента: ").strip())
        grades = _read_grades(input("Новый список оценок через пробел: "))
        update_grades(students, student_id, grades)
        invalidate_cache()
        save_dataset(active_csv_path)
        print(f"Оценки обновлены. Изменения сохранены в {active_csv_path}.")

    def show_stats():
        nonlocal stats_cache
        if stats_cache is None:
            stats_cache = get_group_stats(students)
        stats = stats_cache
        print(f"Количество студентов: {stats['count']}")
        print(f"Общий средний балл: {stats['overall_avg']:.2f}")
        best, worst = stats["best_student"], stats["worst_student"]
        print(f"Лучший студент: {best.full_name} ({best.average:.2f})" if best else "Лучший студент: нет данных")
        print(f"Худший студент: {worst.full_name} ({worst.average:.2f})" if worst else "Худший студент: нет данных")

    def export():
        path = input("Путь для экспорта [data/top_students.csv]: ").strip() or "data/top_students.csv"
        n = int(input("Количество студентов N: ").strip())
        export_top_n(path, students, n)
        print(f"ТОП-{n} экспортирован в {path}")

    def sort_and_show():
        key = input("Сортировать по avg, name или id: ").strip().lower()
        if key not in sorted_cache:
            sorted_cache[key] = sort_students(students, sort_by=key)
        _print_students(sorted_cache[key])

    def exit_app():
        print("Работа завершена.")
        raise SystemExit

    handlers = {
        "0": exit_app,
        "1": load_students,
        "2": save_students,
        "3": lambda: _print_students(students),
        "4": add,
        "5": remove,
        "6": update,
        "7": show_stats,
        "8": export,
        "9": sort_and_show,
    }

    while True:
        print(menu)
        try:
            choice = input("Выберите пункт: ").strip()
            handler = handlers.get(choice)
            if handler is None:
                print("Неизвестный пункт меню. Выберите значение от 0 до 9.")
                continue
            handler()
        except (ValueError, StudentAppError) as exc:
            print(f"Ошибка: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\nРабота завершена.")
            break



if __name__ == "__main__":
    main()