import csv
import pytest
from lab.errors import CSVFormatError
from lab.io_utils import export_top_n, load_from_csv, save_to_csv
from lab.models import Student


def test_csv_roundtrip(tmp_path):
    path = tmp_path / "students.csv"
    students = [Student(1, "Анна Иванова", [90, None]), Student(2, "Иван Петров", [75])]
    save_to_csv(str(path), students)
    loaded = load_from_csv(str(path))
    assert [(s.id, s.full_name, s.grades) for s in loaded] == [
        (1, "Анна Иванова", [90, None]), (2, "Иван Петров", [75, None])
    ]


def test_load_without_header(tmp_path):
    path = tmp_path / "plain.csv"
    path.write_text("1,Анна,90,\n2,Иван,,75\n", encoding="utf-8")
    assert [s.grades for s in load_from_csv(str(path))] == [[90, None], [None, 75]]


def test_invalid_csv_raises(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("id,name,grade1\n1,Анна,101\n", encoding="utf-8")
    with pytest.raises(CSVFormatError):
        load_from_csv(str(path))


def test_export_top_n(tmp_path):
    path = tmp_path / "top.csv"
    export_top_n(str(path), [Student(1, "Анна", [70]), Student(2, "Иван", [95])], 1)
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    assert rows[1] == ["2", "Иван", "95.00", "95"]
