"""
Web UI entry point for Todo List Manager.

Starts the local HTTP server serving the web interface and REST API.
By default, tasks are persisted locally in SQLite (data/tasks.db).
Pass --in-memory for ephemeral session-only storage.
"""

import argparse
import sys
from pathlib import Path

# Ensure src/ is on sys.path even if invoked from repository root
SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from application.task_service import TaskService
from infrastructure.sqlite_task_repository import SqliteTaskRepository
from infrastructure.task_repository import TaskRepository
from infrastructure.web.server import create_web_server


def run_web_ui(
    host: str = "127.0.0.1",
    port: int = 8000,
    in_memory: bool = False,
    db_path: str | None = None,
) -> None:
    """Initialize repository, service, and run the Web UI HTTP server."""
    if in_memory:
        repository = TaskRepository()
        storage_mode = "memory"
    else:
        resolved_db = Path(db_path) if db_path else PROJECT_ROOT / "data" / "tasks.db"
        repository = SqliteTaskRepository(resolved_db)
        storage_mode = "sqlite"

    service = TaskService(repository)
    server = create_web_server(service, host=host, port=port, storage_mode=storage_mode)

    actual_host, actual_port = server.server_address
    print(
        f"Todo List Manager Web UI ({storage_mode}) running at http://{actual_host}:{actual_port}",
        flush=True,
    )
    print("Press Ctrl+C to stop the server.", flush=True)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Web UI server...", flush=True)
    finally:
        server.server_close()
        if hasattr(repository, "close"):
            repository.close()


def main() -> None:
    """Parse CLI arguments and launch the Web UI server."""
    parser = argparse.ArgumentParser(description="Run Todo List Manager Web UI")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    parser.add_argument("--in-memory", action="store_true", help="Use in-memory storage instead of SQLite")
    parser.add_argument("--db", default=None, help="Custom SQLite database path")
    args = parser.parse_args()
    run_web_ui(host=args.host, port=args.port, in_memory=args.in_memory, db_path=args.db)


if __name__ == "__main__":
    main()
