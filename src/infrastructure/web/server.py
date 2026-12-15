"""
Infrastructure layer: Web UI HTTP server and REST API.

Provides a lightweight, zero-dependency HTTP server built on Python's standard
library that serves the Todo List Manager web interface and exposes a JSON API
backed by TaskService.
"""

from dataclasses import asdict
from datetime import date, datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
from typing import Any
from urllib.parse import urlparse

from application.task_service import TaskService
from domain.task import Task

STATIC_DIR = Path(__file__).resolve().parent / "static"

STATIC_ROUTES: dict[str, tuple[str, str]] = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
}

MAX_REQUEST_BYTES = 256 * 1024  # 256 KB cap for JSON payloads & imports
MAX_IMPORT_TASKS = 200
TASK_ITEM_PATTERN = re.compile(r"^/api/tasks/(\d+)$")
TASK_ACTION_PATTERN = re.compile(r"^/api/tasks/(\d+)/(complete|incomplete)$")


class TodoWebServer(ThreadingHTTPServer):
    """
    Threaded HTTP server holding a shared TaskService and synchronization lock.
    """

    daemon_threads = True
    allow_reuse_address = True

    def __init__(
        self,
        server_address: tuple[str, int],
        task_service: TaskService,
        storage_mode: str = "memory",
    ) -> None:
        self.task_service = task_service
        self.storage_mode = storage_mode
        self.service_lock = threading.Lock()
        super().__init__(server_address, TodoRequestHandler)


class TodoRequestHandler(BaseHTTPRequestHandler):
    """
    HTTP request handler for static UI assets and Task REST API endpoints.
    """

    server: TodoWebServer

    def log_message(self, format: str, *args: Any) -> None:
        """Suppress noisy default stderr access logs during tests/runs."""
        return

    def _send_json(
        self,
        status: HTTPStatus,
        payload: dict[str, Any],
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _send_error_json(self, status: HTTPStatus, message: str) -> None:
        self._send_json(status, {"error": message})

    def _serve_static(self, filename: str, content_type: str) -> None:
        file_path = STATIC_DIR / filename
        if not file_path.is_file():
            self._send_error_json(HTTPStatus.NOT_FOUND, "Asset not found")
            return

        content = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _read_json_body(self) -> dict[str, Any]:
        raw_length = self.headers.get("Content-Length", "0")
        try:
            content_length = int(raw_length)
        except ValueError as exc:
            raise ValueError("Invalid Content-Length header") from exc

        if content_length < 0 or content_length > MAX_REQUEST_BYTES:
            raise ValueError("Request payload size out of bounds")

        if content_length == 0:
            return {}

        raw_body = self.rfile.read(content_length)
        try:
            parsed = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Invalid JSON request body") from exc

        if not isinstance(parsed, dict):
            raise ValueError("JSON body must be an object")

        return parsed

    @staticmethod
    def _serialize_task(task: Task) -> dict[str, Any]:
        return asdict(task)

    def _build_task_list_payload(self) -> dict[str, Any]:
        tasks = self.server.task_service.get_all_tasks()
        today_iso = date.today().isoformat()
        completed_count = sum(1 for task in tasks if task.completed)
        overdue_count = sum(
            1
            for task in tasks
            if not task.completed and task.due_date and task.due_date < today_iso
        )
        return {
            "tasks": [self._serialize_task(task) for task in tasks],
            "stats": {
                "total": len(tasks),
                "completed": completed_count,
                "incomplete": len(tasks) - completed_count,
                "overdue": overdue_count,
            },
            "storage": self.server.storage_mode,
        }

    @staticmethod
    def _extract_optional_str(body: dict[str, Any], field: str, default: str | None = None) -> str | None:
        if field not in body or body[field] is None:
            return default
        value = body[field]
        if not isinstance(value, str):
            raise ValueError(f"{field.replace('_', ' ').capitalize()} must be a string")
        return value

    def do_GET(self) -> None:
        path = urlparse(self.path).path

        if path in STATIC_ROUTES:
            filename, content_type = STATIC_ROUTES[path]
            self._serve_static(filename, content_type)
            return

        if path == "/api/tasks":
            with self.server.service_lock:
                payload = self._build_task_list_payload()
            self._send_json(HTTPStatus.OK, payload)
            return

        if path == "/api/tasks/export":
            with self.server.service_lock:
                tasks = [
                    self._serialize_task(t)
                    for t in self.server.task_service.get_all_tasks()
                ]
            export_payload = {
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "count": len(tasks),
                "tasks": tasks,
            }
            self._send_json(
                HTTPStatus.OK,
                export_payload,
                extra_headers={
                    "Content-Disposition": 'attachment; filename="todo-tasks-export.json"'
                },
            )
            return

        item_match = TASK_ITEM_PATTERN.match(path)
        if item_match:
            task_id = int(item_match.group(1))
            with self.server.service_lock:
                task = self.server.task_service.get_task(task_id)
            if task is None:
                self._send_error_json(
                    HTTPStatus.NOT_FOUND, f"Task with ID {task_id} not found."
                )
                return
            self._send_json(HTTPStatus.OK, {"task": self._serialize_task(task)})
            return

        self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found")

    def _handle_import(self) -> None:
        try:
            body = self._read_json_body()
            raw_tasks = body.get("tasks")
            if not isinstance(raw_tasks, list):
                raise ValueError("Import payload must contain a 'tasks' list")
            if len(raw_tasks) > MAX_IMPORT_TASKS:
                raise ValueError(f"Cannot import more than {MAX_IMPORT_TASKS} tasks at once")

            imported_count = 0
            with self.server.service_lock:
                for idx, item in enumerate(raw_tasks, start=1):
                    if not isinstance(item, dict):
                        raise ValueError(f"Task entry #{idx} must be an object")

                    title = self._extract_optional_str(item, "title", "")
                    description = self._extract_optional_str(item, "description", "")
                    priority = self._extract_optional_str(item, "priority", "medium")
                    due_date = self._extract_optional_str(item, "due_date", "")
                    category = self._extract_optional_str(item, "category", "")
                    completed = bool(item.get("completed", False))

                    created = self.server.task_service.add_task(
                        title or "",
                        description or "",
                        priority=priority or "medium",
                        due_date=due_date or "",
                        category=category or "",
                    )
                    if completed:
                        self.server.task_service.mark_task_complete(created.id)
                    imported_count += 1

            self._send_json(HTTPStatus.CREATED, {"imported": imported_count})
        except ValueError as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))

    def do_POST(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/tasks/clear-completed":
            with self.server.service_lock:
                cleared = self.server.task_service.clear_completed()
            self._send_json(HTTPStatus.OK, {"cleared": cleared})
            return

        if path == "/api/tasks/mark-all-complete":
            with self.server.service_lock:
                updated = self.server.task_service.mark_all_complete()
            self._send_json(HTTPStatus.OK, {"updated": updated})
            return

        if path == "/api/tasks/import":
            self._handle_import()
            return

        if path != "/api/tasks":
            self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found")
            return

        try:
            body = self._read_json_body()
            title = self._extract_optional_str(body, "title", "")
            description = self._extract_optional_str(body, "description", "")
            priority = self._extract_optional_str(body, "priority", "medium")
            due_date = self._extract_optional_str(body, "due_date", "")
            category = self._extract_optional_str(body, "category", "")

            with self.server.service_lock:
                task = self.server.task_service.add_task(
                    title or "",
                    description or "",
                    priority=priority or "medium",
                    due_date=due_date or "",
                    category=category or "",
                )
            self._send_json(HTTPStatus.CREATED, {"task": self._serialize_task(task)})
        except ValueError as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))

    def do_PUT(self) -> None:
        path = urlparse(self.path).path
        item_match = TASK_ITEM_PATTERN.match(path)
        if not item_match:
            self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found")
            return

        task_id = int(item_match.group(1))
        try:
            body = self._read_json_body()
            title = self._extract_optional_str(body, "title", None)
            description = self._extract_optional_str(body, "description", None)
            priority = self._extract_optional_str(body, "priority", None)
            due_date = self._extract_optional_str(body, "due_date", None)
            category = self._extract_optional_str(body, "category", None)

            with self.server.service_lock:
                task = self.server.task_service.update_task(
                    task_id,
                    title,
                    description,
                    priority=priority,
                    due_date=due_date,
                    category=category,
                )

            if task is None:
                self._send_error_json(
                    HTTPStatus.NOT_FOUND, f"Task with ID {task_id} not found."
                )
                return

            self._send_json(HTTPStatus.OK, {"task": self._serialize_task(task)})
        except ValueError as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))

    def do_PATCH(self) -> None:
        path = urlparse(self.path).path
        action_match = TASK_ACTION_PATTERN.match(path)
        if not action_match:
            self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found")
            return

        task_id = int(action_match.group(1))
        action = action_match.group(2)

        try:
            with self.server.service_lock:
                if action == "complete":
                    task = self.server.task_service.mark_task_complete(task_id)
                else:
                    task = self.server.task_service.mark_task_incomplete(task_id)

            if task is None:
                self._send_error_json(
                    HTTPStatus.NOT_FOUND, f"Task with ID {task_id} not found."
                )
                return

            self._send_json(HTTPStatus.OK, {"task": self._serialize_task(task)})
        except ValueError as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))

    def do_DELETE(self) -> None:
        path = urlparse(self.path).path
        item_match = TASK_ITEM_PATTERN.match(path)
        if not item_match:
            self._send_error_json(HTTPStatus.NOT_FOUND, "Endpoint not found")
            return

        task_id = int(item_match.group(1))
        try:
            with self.server.service_lock:
                deleted = self.server.task_service.delete_task(task_id)

            if not deleted:
                self._send_error_json(
                    HTTPStatus.NOT_FOUND, f"Task with ID {task_id} not found."
                )
                return

            self._send_json(HTTPStatus.OK, {"deleted": True, "id": task_id})
        except ValueError as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))


def create_web_server(
    task_service: TaskService,
    host: str = "127.0.0.1",
    port: int = 8000,
    storage_mode: str = "memory",
) -> TodoWebServer:
    """
    Create and configure a TodoWebServer instance bound to host and port.
    """
    return TodoWebServer((host, port), task_service, storage_mode=storage_mode)
