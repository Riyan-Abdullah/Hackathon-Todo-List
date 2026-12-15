"""
Automated integration tests for the Todo List Manager Web UI, REST API,
priorities/due dates/categories, bulk operations, export/import, and SQLite persistence.
"""

import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from application.task_service import TaskService
from infrastructure.sqlite_task_repository import SqliteTaskRepository
from infrastructure.task_repository import TaskRepository
from infrastructure.web.server import create_web_server


class TestTodoWebUI(unittest.TestCase):
    """Test static UI serving and full CRUD API lifecycle."""

    def setUp(self) -> None:
        self.repo = TaskRepository()
        self.service = TaskService(self.repo)
        self.server = create_web_server(self.service, host="127.0.0.1", port=0, storage_mode="memory")
        self.port = self.server.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def _request_json(
        self,
        method: str,
        path: str,
        payload: dict | None = None,
    ) -> tuple[int, dict]:
        data = None
        headers = {}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = Request(f"{self.base_url}{path}", data=data, headers=headers, method=method)
        try:
            with urlopen(req, timeout=3) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                return resp.status, body
        except HTTPError as err:
            body = json.loads(err.read().decode("utf-8"))
            return err.code, body

    def test_static_assets_served(self) -> None:
        for path, expected_snippet in [
            ("/", "Todo List Manager"),
            ("/styles.css", ".app-shell"),
            ("/app.js", "/api/tasks/clear-completed"),
        ]:
            with urlopen(f"{self.base_url}{path}", timeout=3) as resp:
                self.assertEqual(resp.status, 200)
                text = resp.read().decode("utf-8")
                self.assertIn(expected_snippet, text)

    def test_full_crud_priority_due_date_and_bulk_ops(self) -> None:
        # Initially empty
        status, data = self._request_json("GET", "/api/tasks")
        self.assertEqual(status, 200)
        self.assertEqual(data["tasks"], [])
        self.assertEqual(data["stats"], {"total": 0, "completed": 0, "incomplete": 0, "overdue": 0})
        self.assertEqual(data["storage"], "memory")

        # Validation checks
        status, err = self._request_json("POST", "/api/tasks", {"title": "   ", "description": "x"})
        self.assertEqual(status, 400)
        self.assertIn("Title cannot be empty", err["error"])

        status, err = self._request_json(
            "POST",
            "/api/tasks",
            {"title": "Bad priority", "priority": "urgent"},
        )
        self.assertEqual(status, 400)
        self.assertIn("Priority must be", err["error"])

        status, err = self._request_json(
            "POST",
            "/api/tasks",
            {"title": "Bad date", "due_date": "16-12-2026"},
        )
        self.assertEqual(status, 400)
        self.assertIn("YYYY-MM-DD", err["error"])

        # Create overdue high-priority task + normal task
        status, created = self._request_json(
            "POST",
            "/api/tasks",
            {
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "priority": "high",
                "due_date": "2020-01-01",
                "category": "Shopping",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(created["task"]["id"], 1)
        self.assertEqual(created["task"]["priority"], "high")
        self.assertEqual(created["task"]["due_date"], "2020-01-01")
        self.assertEqual(created["task"]["category"], "Shopping")

        status, _ = self._request_json(
            "POST",
            "/api/tasks",
            {"title": "Read docs", "description": "", "priority": "low", "category": "Study"},
        )
        self.assertEqual(status, 201)

        # Check overdue stat
        status, list_data = self._request_json("GET", "/api/tasks")
        self.assertEqual(status, 200)
        self.assertEqual(list_data["stats"]["total"], 2)
        self.assertEqual(list_data["stats"]["overdue"], 1)

        # Mark complete & incomplete
        status, completed = self._request_json("PATCH", "/api/tasks/1/complete")
        self.assertEqual(status, 200)
        self.assertTrue(completed["task"]["completed"])

        status, incomplete = self._request_json("PATCH", "/api/tasks/1/incomplete")
        self.assertEqual(status, 200)
        self.assertFalse(incomplete["task"]["completed"])

        # Update task fields
        status, updated = self._request_json(
            "PUT",
            "/api/tasks/1",
            {
                "title": "Buy groceries & fruit",
                "description": "Milk, apples",
                "priority": "medium",
                "due_date": "",
                "category": "Personal",
            },
        )
        self.assertEqual(status, 200)
        self.assertEqual(updated["task"]["priority"], "medium")
        self.assertEqual(updated["task"]["due_date"], "")
        self.assertEqual(updated["task"]["category"], "Personal")

        # Export & Import
        status, exported = self._request_json("GET", "/api/tasks/export")
        self.assertEqual(status, 200)
        self.assertEqual(exported["count"], 2)

        # Bulk mark all complete and clear completed
        status, mark_res = self._request_json("POST", "/api/tasks/mark-all-complete")
        self.assertEqual(status, 200)
        self.assertEqual(mark_res["updated"], 2)

        status, clear_res = self._request_json("POST", "/api/tasks/clear-completed")
        self.assertEqual(status, 200)
        self.assertEqual(clear_res["cleared"], 2)

        # Import exported tasks back
        status, import_res = self._request_json("POST", "/api/tasks/import", {"tasks": exported["tasks"]})
        self.assertEqual(status, 201)
        self.assertEqual(import_res["imported"], 2)

        # Verify IDs continued sequentially (3 and 4)
        status, after_import = self._request_json("GET", "/api/tasks")
        self.assertEqual([t["id"] for t in after_import["tasks"]], [3, 4])


class TestSqlitePersistence(unittest.TestCase):
    """Verify tasks and monotonic IDs survive repository/service restarts."""

    def test_persistence_across_restarts(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test_tasks.db"

            repo1 = SqliteTaskRepository(db_path)
            svc1 = TaskService(repo1)
            t1 = svc1.add_task("Persistent Task 1", "Details", priority="high", due_date="2026-12-31", category="Work")
            t2 = svc1.add_task("Persistent Task 2", "")
            svc1.mark_task_complete(t1.id)
            svc1.delete_task(t2.id)
            repo1.close()

            # Reopen fresh repository & service pointing to same DB
            repo2 = SqliteTaskRepository(db_path)
            svc2 = TaskService(repo2)
            tasks = svc2.get_all_tasks()
            self.assertEqual(len(tasks), 1)
            self.assertEqual(tasks[0].id, 1)
            self.assertTrue(tasks[0].completed)
            self.assertEqual(tasks[0].priority, "high")
            self.assertEqual(tasks[0].due_date, "2026-12-31")
            self.assertEqual(tasks[0].category, "Work")

            # Next ID must be 3 (ID 2 was deleted and must not be reused)
            t3 = svc2.add_task("After Restart", "ID should be 3")
            self.assertEqual(t3.id, 3)
            repo2.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
