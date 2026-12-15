"""
Infrastructure layer: SqliteTaskRepository

Provides persistent SQLite storage for Task entities using Python's built-in
sqlite3 module. Preserves sequential non-reused IDs across restarts.
"""

from pathlib import Path
import sqlite3
import threading

from domain.task import Task


class SqliteTaskRepository:
    """
    SQLite-backed repository for Task entities.

    Implements the same storage interface as TaskRepository while persisting
    tasks and the monotonic ID counter to disk.
    """

    def __init__(self, db_path: str | Path = "data/tasks.db") -> None:
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    priority TEXT NOT NULL DEFAULT 'medium',
                    due_date TEXT NOT NULL DEFAULT '',
                    category TEXT NOT NULL DEFAULT ''
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> Task:
        return Task(
            id=int(row["id"]),
            title=str(row["title"]),
            description=str(row["description"]),
            completed=bool(row["completed"]),
            priority=str(row["priority"]),
            due_date=str(row["due_date"]),
            category=str(row["category"]),
        )

    def get_next_id(self) -> int:
        """Return the next monotonic task ID, surviving restarts and deletions."""
        with self._lock:
            row = self._conn.execute(
                "SELECT value FROM meta WHERE key = 'next_id'"
            ).fetchone()
            stored_next = int(row["value"]) if row else 1

            max_row = self._conn.execute(
                "SELECT COALESCE(MAX(id), 0) AS max_id FROM tasks"
            ).fetchone()
            min_allowed = int(max_row["max_id"]) + 1
            return max(stored_next, min_allowed)

    def set_next_id(self, next_id: int) -> None:
        """Persist the next monotonic task ID."""
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO meta (key, value) VALUES ('next_id', ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (str(next_id),),
            )

    def save(self, task: Task) -> None:
        """Insert or update a task in SQLite storage."""
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO tasks (id, title, description, completed, priority, due_date, category)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    description = excluded.description,
                    completed = excluded.completed,
                    priority = excluded.priority,
                    due_date = excluded.due_date,
                    category = excluded.category
                """,
                (
                    task.id,
                    task.title,
                    task.description,
                    1 if task.completed else 0,
                    task.priority,
                    task.due_date,
                    task.category,
                ),
            )

    def find_by_id(self, task_id: int) -> Task | None:
        """Retrieve a task by ID, or None if not found."""
        with self._lock:
            row = self._conn.execute(
                """
                SELECT id, title, description, completed, priority, due_date, category
                FROM tasks
                WHERE id = ?
                """,
                (task_id,),
            ).fetchone()
            return self._row_to_task(row) if row else None

    def find_all(self) -> list[Task]:
        """Retrieve all tasks ordered by ID."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT id, title, description, completed, priority, due_date, category
                FROM tasks
                ORDER BY id ASC
                """
            ).fetchall()
            return [self._row_to_task(row) for row in rows]

    def delete(self, task_id: int) -> bool:
        """Delete a task by ID. Returns True if a row was removed."""
        with self._lock, self._conn:
            cursor = self._conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cursor.rowcount > 0

    def count(self) -> int:
        """Return total number of stored tasks."""
        with self._lock:
            row = self._conn.execute("SELECT COUNT(*) AS cnt FROM tasks").fetchone()
            return int(row["cnt"])

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        with self._lock:
            self._conn.close()
