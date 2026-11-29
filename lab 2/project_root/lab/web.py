from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from .errors import StudentAppError
from .io_utils import export_top_n, load_from_csv, save_to_csv
from .models import Student
from .processing import (
    add_student,
    filter_students_by_average,
    get_group_stats,
    remove_student,
    sort_students,
    update_grades,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "students.csv"
TOP_CSV_FILE = BASE_DIR / "data" / "top_students.csv"
TEMPLATES_DIR = BASE_DIR / "templates"
TEMPLATES_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Студенты — Консоль и Web")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

INDEX_HTML = TEMPLATES_DIR / "index.html"
INDEX_HTML.write_text(
    """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Учёт студентов и оценок</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; max-width: 980px; margin: 2rem auto; padding: 0 1rem; color: #1f2937; }
    h1, h2 { margin-top: 0; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem; margin-bottom: 1.5rem; }
    .card { border: 1px solid #d1d5db; border-radius: 8px; padding: 1rem; background: #fafafa; }
    .stats { display: flex; flex-wrap: wrap; gap: 1.5rem; margin-bottom: 1.5rem; padding: 0.75rem 1rem; background: #f3f4f6; border-radius: 8px; }
    .msg { padding: 0.75rem 1rem; border-radius: 6px; margin-bottom: 1rem; background: #ecfdf5; border: 1px solid #6ee7b7; }
    .err { padding: 0.75rem 1rem; border-radius: 6px; margin-bottom: 1rem; background: #fef2f2; border: 1px solid #fca5a5; color: #991b1b; }
    label { display: block; font-size: 0.875rem; margin-top: 0.5rem; }
    input, select { width: 100%; box-sizing: border-box; padding: 0.4rem 0.5rem; margin-top: 0.25rem; border: 1px solid #9ca3af; border-radius: 4px; }
    button, .btn { margin-top: 0.75rem; padding: 0.45rem 0.8rem; border: 1px solid #374151; background: #111827; color: #fff; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; font-size: 0.875rem; }
    button.secondary, .btn.secondary { background: #fff; color: #111827; }
    button.danger { background: #991b1b; border-color: #991b1b; }
    table { width: 100%; border-collapse: collapse; margin-top: 0.75rem; }
    th, td { border: 1px solid #d1d5db; padding: 0.5rem 0.65rem; text-align: left; }
    th { background: #f9fafb; }
    form.inline { display: inline; }
    .toolbar { display: flex; flex-wrap: wrap; gap: 0.75rem; align-items: end; margin-bottom: 0.75rem; }
    .toolbar > div { min-width: 150px; }
  </style>
</head>
<body>
  <h1>Учёт студентов и оценок</h1>

  {% if message %}
    <div class="msg">{{ message }}</div>
  {% endif %}
  {% if error %}
    <div class="err">{{ error }}</div>
  {% endif %}

  <div class="stats">
    <div><strong>Студентов:</strong> {{ stats.count }}</div>
    <div><strong>Общий средний:</strong> {{ "%.2f"|format(stats.overall_avg) }}</div>
    <div><strong>Лучший:</strong> {{ stats.best_student.full_name ~ " (" ~ "%.2f"|format(stats.best_student.average) ~ ")" if stats.best_student else "—" }}</div>
    <div><strong>Худший:</strong> {{ stats.worst_student.full_name ~ " (" ~ "%.2f"|format(stats.worst_student.average) ~ ")" if stats.worst_student else "—" }}</div>
  </div>

  <div class="card">
      <h2>Добавить студента</h2>
      <form method="post" action="/students/add">
        <label>ID (целое &gt; 0)
          <input type="number" name="student_id" min="1" required />
        </label>
        <label>ФИО
          <input type="text" name="full_name" placeholder="Иванов Иван" required />
        </label>
        <label>Оценки через запятую (0–100, '-' — пропуск)
          <input type="text" name="grades_raw" placeholder="90, 85, -, 78" />
        </label>
        <button type="submit">Добавить</button>
      </form>
    </div>

    <div class="card">
      <h2>Обновить оценки по ID</h2>
      <form method="post" action="/students/grades">
        <label>ID студента
          <input type="number" name="student_id" min="1" value="{{ edit_id or '' }}" required />
        </label>
        <label>Новые оценки через запятую (0–100, '-' — пропуск)
          <input type="text" name="grades_raw" value="{{ edit_grades or '' }}" placeholder="100, 95, -" />
        </label>
        <button type="submit">Сохранить оценки</button>
      </form>
    </div>

    <div class="card">
      <h2>Экспорт ТОП-N в CSV</h2>
      <form method="post" action="/export-top">
        <label>Количество студентов N
          <input type="number" name="n" min="1" value="3" required />
        </label>
        <button type="submit">Сформировать CSV</button>
        {% if has_top_csv %}
          <a class="btn secondary" href="/download-top">Скачать top_students.csv</a>
        {% endif %}
      </form>
    </div>
  </div>

  <div class="card">
    <h2>Список студентов</h2>
    <form id="filter-form" method="get" action="/" class="toolbar">
      <div>
        <label>Сортировка
          <select id="sort-by" name="sort_by">
            <option value="id" {{ "selected" if sort_by == "id" else "" }}>По ID</option>
            <option value="name" {{ "selected" if sort_by == "name" else "" }}>По ФИО</option>
            <option value="avg" {{ "selected" if sort_by == "avg" else "" }}>По среднему баллу</option>
          </select>
        </label>
      </div>
      <div>
        <label>Мин. средний балл
          <input id="min-avg" type="number" step="0.01" name="min_avg" value="{{ min_avg if min_avg is not none else '' }}" placeholder="0.0" />
        </label>
      </div>
    </form>

    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>ФИО</th>
          <th>Оценки</th>
          <th>Средний балл</th>
          <th>Действия</th>
        </tr>
      </thead>
      <tbody id="students-tbody">
        {% for s in students %}
        <tr>
          <td>{{ s.id }}</td>
          <td>{{ s.full_name }}</td>
          <td>
            {% if s.grades %}
              {% for g in s.grades %}{{ "—" if g is none else g }}{% if not loop.last %}, {% endif %}{% endfor %}
            {% else %}
              —
            {% endif %}
          </td>
          <td>{{ "%.2f"|format(s.average) }}</td>
          <td>
            <a class="btn secondary" href="/?edit_id={{ s.id }}&sort_by={{ sort_by }}{% if min_avg is not none %}&min_avg={{ min_avg }}{% endif %}">Оценки</a>
            <form class="inline" method="post" action="/students/{{ s.id }}/delete">
              <button type="submit" class="danger">Удалить</button>
            </form>
          </td>
        </tr>
        {% else %}
        <tr><td colspan="5">Список студентов пуст.</td></tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  <script>
    const filterForm = document.getElementById("filter-form");
    const sortSelect = document.getElementById("sort-by");
    const minAvgInput = document.getElementById("min-avg");
    const resetBtn = document.getElementById("reset-filter");
    const tbody = document.getElementById("students-tbody");

    function escapeHtml(text) {
      const div = document.createElement("div");
      div.textContent = text;
      return div.innerHTML;
    }

    async function refreshStudents() {
      const params = new URLSearchParams();
      params.set("sort_by", sortSelect.value);
      if (minAvgInput.value.trim() !== "") {
        params.set("min_avg", minAvgInput.value.trim());
      }

      const res = await fetch(`/api/students?${params.toString()}`);
      if (!res.ok) return;
      const students = await res.json();

      // Обновляем URL в адресной строке без перезагрузки
      window.history.replaceState({}, "", `/?${params.toString()}`);

      if (students.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5">Список студентов пуст.</td></tr>';
        return;
      }

      tbody.innerHTML = students.map((s) => `
        <tr>
          <td>${s.id}</td>
          <td>${escapeHtml(s.full_name)}</td>
          <td>${escapeHtml(s.grades)}</td>
          <td>${s.average}</td>
          <td>
            <a class="btn secondary" href="/?edit_id=${s.id}&${params.toString()}">Оценки</a>
            <form class="inline" method="post" action="/students/${s.id}/delete">
              <button type="submit" class="danger">Удалить</button>
            </form>
          </td>
        </tr>
      `).join("");
    }

    let filterTimer = null;

    sortSelect.addEventListener("change", refreshStudents);
    minAvgInput.addEventListener("input", () => {
      clearTimeout(filterTimer);
      filterTimer = setTimeout(refreshStudents, 200);
    });
    filterForm.addEventListener("submit", (e) => {
      e.preventDefault();
      refreshStudents();
    });
    resetBtn.addEventListener("click", () => {
      sortSelect.value = "id";
      minAvgInput.value = "";
      refreshStudents();
    });
  </script>
</body>
</html>
""",
    encoding="utf-8",
)


def parse_grades(raw: str) -> list[Optional[int]]:
    if not raw.strip():
        return []
    grades: list[Optional[int]] = []
    for token in raw.replace(",", " ").split():
        if token == "-":
            grades.append(None)
        else:
            try:
                grades.append(int(token))
            except ValueError as exc:
                raise ValueError(f"Некорректная оценка: {token!r}") from exc
    return grades


def _load_students() -> list[Student]:
    if not DATA_FILE.exists():
        save_to_csv(str(DATA_FILE), [])
    return load_from_csv(str(DATA_FILE))


def _save_students(students: list[Student]) -> None:
    save_to_csv(str(DATA_FILE), students)


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    sort_by: str = "id",
    min_avg: Optional[str] = None,
    edit_id: Optional[int] = None,
    message: Optional[str] = None,
    error: Optional[str] = None,
):
    students = _load_students()
    stats = get_group_stats(students)

    parsed_min_avg: Optional[float] = None
    if min_avg is not None and min_avg.strip() != "":
        try:
            parsed_min_avg = float(min_avg)
            students = filter_students_by_average(students, parsed_min_avg)
        except ValueError:
            error = "Некорректный минимальный средний балл"

    try:
        displayed = sort_students(students, sort_by=sort_by)
    except ValueError:
        sort_by = "id"
        displayed = sort_students(students, sort_by="id")

    edit_grades_str = ""
    if edit_id is not None:
        target = next((s for s in students if s.id == edit_id), None)
        if target:
            edit_grades_str = ", ".join("-" if g is None else str(g) for g in target.grades)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "students": displayed,
            "stats": stats,
            "sort_by": sort_by,
            "min_avg": parsed_min_avg,
            "edit_id": edit_id,
            "edit_grades": edit_grades_str,
            "has_top_csv": TOP_CSV_FILE.exists(),
            "message": message,
            "error": error,
        },
    )

@app.get("/api/students")
def api_students(sort_by: str = "id", min_avg: Optional[str] = None):
    students = _load_students()

    if min_avg is not None and min_avg.strip() != "":
        try:
            parsed_min_avg = float(min_avg)
            students = filter_students_by_average(students, parsed_min_avg)
        except ValueError:
            pass

    try:
        displayed = sort_students(students, sort_by=sort_by)
    except ValueError:
        displayed = sort_students(students, sort_by="id")

    return [
        {
            "id": s.id,
            "full_name": s.full_name,
            "grades": ", ".join("—" if g is None else str(g) for g in s.grades) or "—",
            "average": f"{s.average:.2f}",
        }
        for s in displayed
    ]

@app.post("/students/add")
def web_add_student(
    student_id: int = Form(...),
    full_name: str = Form(...),
    grades_raw: str = Form(""),
):
    try:
        students = _load_students()
        grades = parse_grades(grades_raw)
        new_student = Student(student_id, full_name.strip(), grades)
        add_student(students, new_student)
        _save_students(students)
        return RedirectResponse(url="/?message=Студент+добавлен", status_code=303)
    except (ValueError, StudentAppError) as exc:
        from urllib.parse import quote
        return RedirectResponse(url=f"/?error={quote(str(exc))}", status_code=303)


@app.post("/students/grades")
def web_update_grades(
    student_id: int = Form(...),
    grades_raw: str = Form(""),
):
    try:
        students = _load_students()
        grades = parse_grades(grades_raw)
        update_grades(students, student_id, grades)
        _save_students(students)
        return RedirectResponse(url="/?message=Оценки+обновлены", status_code=303)
    except (ValueError, StudentAppError) as exc:
        from urllib.parse import quote
        return RedirectResponse(url=f"/?error={quote(str(exc))}", status_code=303)


@app.post("/students/{student_id}/delete")
def web_delete_student(student_id: int):
    try:
        students = _load_students()
        remove_student(students, student_id)
        _save_students(students)
        return RedirectResponse(url="/?message=Студент+удалён", status_code=303)
    except (ValueError, StudentAppError) as exc:
        from urllib.parse import quote
        return RedirectResponse(url=f"/?error={quote(str(exc))}", status_code=303)


@app.post("/export-top")
def web_export_top(n: int = Form(...)):
    try:
        students = _load_students()
        export_top_n(str(TOP_CSV_FILE), students, n)
        return RedirectResponse(url=f"/?message=ТОП-{n}+сохранён", status_code=303)
    except (ValueError, StudentAppError) as exc:
        from urllib.parse import quote
        return RedirectResponse(url=f"/?error={quote(str(exc))}", status_code=303)


@app.get("/download-top")
def download_top():
    return FileResponse(path=str(TOP_CSV_FILE), filename="top_students.csv", media_type="text/csv")