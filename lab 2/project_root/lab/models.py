"""Модели данных приложения."""

from typing import Optional


class Student:
    """Студент, его идентификатор, ФИО и список оценок."""

    def __init__(self, id: int, full_name: str, grades: list[Optional[int]]):
        self.id = id
        self.full_name = full_name
        self.grades = grades

    @property
    def average(self) -> float:
        """Среднее по существующим оценкам; для пустого набора равно 0.0."""
        grades = [grade for grade in self.grades if grade is not None]
        return sum(grades) / len(grades) if grades else 0.0

    @property
    def full_name(self) -> str:
        return self._full_name

    @full_name.setter
    def full_name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("ФИО должно быть непустой строкой")
        self._full_name = value.strip()

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError("ID должен быть положительным целым числом")
        self._id = value

    @property
    def grades(self) -> list[Optional[int]]:
        return self._grades.copy()

    @grades.setter
    def grades(self, value: list[Optional[int]]) -> None:
        if not isinstance(value, list):
            raise ValueError("Оценки должны быть списком")
        for grade in value:
            if grade is not None and (
                not isinstance(grade, int) or isinstance(grade, bool) or not 0 <= grade <= 100
            ):
                raise ValueError("Оценки должны быть целыми числами от 0 до 100 или None")
        self._grades = value.copy()

    def __repr__(self) -> str:
        return f"Student(id={self.id}, full_name={self.full_name!r}, grades={self.grades!r})"
