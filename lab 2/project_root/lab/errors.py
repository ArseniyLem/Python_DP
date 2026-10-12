"""Иерархия исключений приложения."""


class StudentAppError(Exception):
    """Базовое исключение приложения."""


class StudentNotFoundError(StudentAppError):
    """Студент с указанным идентификатором не найден."""


class DuplicateStudentError(StudentAppError):
    """Студент с таким идентификатором уже существует."""


class InvalidStudentDataError(StudentAppError):
    """Некорректные данные студента."""


class CSVFormatError(StudentAppError):
    """Ошибка чтения или записи CSV-файла."""
