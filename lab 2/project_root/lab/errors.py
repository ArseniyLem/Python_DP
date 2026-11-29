class StudentAppError(Exception):
    """Базовое исключение приложения."""
    pass

class StudentNotFoundError(StudentAppError):
    """ошибка поиска студента."""
    pass

class DuplicateStudentError(StudentAppError):
    """Студент с таким идентификатором уже существует."""
    pass

class InvalidStudentDataError(StudentAppError):
    """ошибка данных студента."""
    pass

class CSVFormatError(StudentAppError):
    """ошибка данных CSV файла."""
    pass