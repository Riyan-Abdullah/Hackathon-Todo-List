"""
Main application entry point for Phase I Todo List Manager.

This module initializes all components and starts the console application.
"""

from infrastructure.task_repository import TaskRepository
from application.task_service import TaskService
from infrastructure.cli import ConsoleCLI


def main() -> None:
    """
    Application entry point.

    Initializes the repository, service, and CLI components,
    then starts the interactive console interface.
    """
    # Initialize components following clean architecture layers
    repository = TaskRepository()
    service = TaskService(repository)
    cli = ConsoleCLI(service)

    # Start the application
    cli.run()


if __name__ == "__main__":
    main()
