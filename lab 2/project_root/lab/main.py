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
    while True:
        print(menu)
        try:
            choice = input("Выберите пункт: ").strip()
            if choice == "0":
                print("Работа завершена.")
                break
            if choice == "1":
                path = input("Путь к CSV [data/students.csv]: ").strip() or "data/students.csv"
                students = load_from_csv(path)
                active_csv_path = path
                # Keep the web dashboard's canonical data file in sync with the console dataset.
                save_to_csv("data/students.csv", students)
                print(f"Загружено студентов: {len(students)}")
            elif choice == "2":
                path = input("Путь для сохранения [data/students.csv]: ").strip() or "data/students.csv"
                save_to_csv(path, students)
                active_csv_path = path
                save_to_csv("data/students.csv", students)
                print(f"Сохранено студентов: {len(students)}")
            elif choice == "3":
                _print_students(students)
            elif choice == "4":
                student_id = int(input("ID: ").strip())
                name = input("ФИО: ").strip()
                grades = _read_grades(input("Оценки через пробел (пусто — нет оценок, '-' — пропуск): "))
                add_student(students, Student(student_id, name, grades))
                save_to_csv(active_csv_path, students)
                if active_csv_path != "data/students.csv":
                    save_to_csv("data/students.csv", students)
                print(f"Студент добавлен. Изменения сохранены в {active_csv_path}.")
            elif choice == "5":
                remove_student(students, int(input("ID студента: ").strip()))
                save_to_csv(active_csv_path, students)
                if active_csv_path != "data/students.csv":
                    save_to_csv("data/students.csv", students)
                print(f"Студент удален. Изменения сохранены в {active_csv_path}.")
            elif choice == "6":
                student_id = int(input("ID студента: ").strip())
                grades = _read_grades(input("Новый список оценок через пробел: "))
                update_grades(students, student_id, grades)
                save_to_csv(active_csv_path, students)
                if active_csv_path != "data/students.csv":
                    save_to_csv("data/students.csv", students)
                print(f"Оценки обновлены. Изменения сохранены в {active_csv_path}.")
            elif choice == "7":
                stats = get_group_stats(students)
                print(f"Количество студентов: {stats['count']}")
                print(f"Общий средний балл: {stats['overall_avg']:.2f}")
                best, worst = stats["best_student"], stats["worst_student"]
                print(f"Лучший студент: {best.full_name} ({best.average:.2f})" if best else "Лучший студент: нет данных")
                print(f"Худший студент: {worst.full_name} ({worst.average:.2f})" if worst else "Худший студент: нет данных")
            elif choice == "8":
                path = input("Путь для экспорта [data/top_students.csv]: ").strip() or "data/top_students.csv"
                n = int(input("Количество студентов N: ").strip())
                export_top_n(path, students, n)
                print(f"ТОП-{n} экспортирован в {path}")
            elif choice == "9":
                sort_by = input("Сортировать по avg, name или id: ").strip().lower()
                _print_students(sort_students(students, sort_by=sort_by))
            else:
                print("Неизвестный пункт меню. Выберите значение от 0 до 9.")
        except (ValueError, StudentAppError) as exc:
            print(f"Ошибка: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\nРабота завершена.")
            break


if __name__ == "__main__":
    main()
