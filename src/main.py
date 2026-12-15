"""
Main application entry point for Phase I Todo List Manager.

This module initializes all components and starts either the interactive
console application (default) or the Web UI when --web is passed.
"""

import argparse

from infrastructure.task_repository import TaskRepository
from application.task_service import TaskService
from infrastructure.cli import ConsoleCLI


def main() -> None:
    """
    Application entry point.

    Initializes the repository, service, and selected UI adapter,
    then starts the application.
    """
    parser = argparse.ArgumentParser(description="Phase I Todo List Manager")
    parser.add_argument("--web", action="store_true", help="Launch the Web UI instead of the console CLI")
    parser.add_argument("--host", default="127.0.0.1", help="Web UI host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Web UI port (default: 8000)")
    args = parser.parse_args()

    if args.web:
        from web_main import run_web_ui

        run_web_ui(host=args.host, port=args.port)
        return

    # Initialize components following clean architecture layers
    repository = TaskRepository()
    service = TaskService(repository)
    cli = ConsoleCLI(service)

    # Start the application
    cli.run()


if __name__ == "__main__":
    main()
