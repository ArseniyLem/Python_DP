from typing import Optional

class Student:
    def __init__(self, id: int, full_name: str, grades: list[Optional[int]]):
        self.id = id

        self.full_name = full_name

        self.grades = grades

    @property
    def average(self):
        total = 0
        quantity = 0
        for val in self.grades:
            if val is not None:
                total += val
                quantity += 1
        if quantity == 0:
            return 0.0
        return total / quantity

    @property
    def full_name(self):
        return self._full_name

    @full_name.setter
    def full_name(self, value):
        if not isinstance(value, str):
            raise ValueError("Full name should be str")
        if not value.strip():
            raise ValueError("Full name should consist of name and surname (russian)")
        self._full_name = value

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError("Id should be positive int")
        self._id = value

    @property
    def grades(self):
        return self._grades.copy()

    @grades.setter
    def grades(self, value):
        if not isinstance(value, list):
            raise ValueError("Grades should be a list")
        for val in value:
            if val is not None and (not isinstance(val, int) or isinstance(val, bool) or val > 100 or val < 0):
                raise ValueError("Grade of a student is not correct")
        self._grades = value.copy()