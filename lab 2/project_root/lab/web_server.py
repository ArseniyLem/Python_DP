"""Локальный read-only веб-интерфейс для просмотра студентов."""
from __future__ import annotations

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .io_utils import load_from_csv

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
DATA_FILE = ROOT / "data" / "students.csv"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/students":
            try:
                students = load_from_csv(str(DATA_FILE))
                payload = {
                    "students": [
                        {
                            "id": student.id,
                            "full_name": student.full_name,
                            "grades": student.grades,
                            "average": round(student.average, 4),
                        }
                        for student in students
                    ]
                }
                content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
            except Exception as exc:  # report a readable error to the browser
                content = json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")
                self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Frontend открыт: http://127.0.0.1:8000")
    print(f"Источник данных: {DATA_FILE}")
    print("Для остановки нажмите Ctrl+C.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nВеб-сервер остановлен.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
