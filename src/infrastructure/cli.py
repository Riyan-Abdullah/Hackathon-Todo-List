"""
Infrastructure layer: Console CLI

This module provides the console-based user interface for the todo list application.
Handles menu display, user input, and output formatting.
"""

from application.task_service import TaskService


class ConsoleCLI:
    """
    Console-based command-line interface for task management.

    Provides interactive menu-driven interface with formatted output.
    """

    def __init__(self, task_service: TaskService) -> None:
        """
        Initialize CLI with task service.

        Args:
            task_service: Service for task management operations
        """
        self._task_service = task_service

    def view_all_tasks(self) -> None:
        """
        Display all tasks in a formatted table.

        Shows task ID, completion status, title, and description.
        Displays "No tasks found" if the task list is empty.
        """
        tasks = self._task_service.get_all_tasks()

        if not tasks:
            print("\nNo tasks found.")
            return

        print("\n--- Task List ---")
        print("ID | Status | Title              | Description")
        print("---+--------+--------------------+------------------------")

        for task in tasks:
            status = "[X]" if task.completed else "[ ]"
            # Truncate title and description for display
            title_display = task.title[:20].ljust(20) if len(task.title) <= 20 else task.title[:17] + "..."
            desc_display = task.description[:24] if len(task.description) <= 24 else task.description[:21] + "..."
            print(f"{task.id:3} | {status:6} | {title_display} | {desc_display}")

        # Summary count
        complete_count = sum(1 for t in tasks if t.completed)
        incomplete_count = len(tasks) - complete_count
        print(f"\nTotal: {len(tasks)} task(s) ({complete_count} complete, {incomplete_count} incomplete)")

    def add_task_interactive(self) -> None:
        """
        Prompt user for task details and create a new task.

        Asks for title (required) and description (optional).
        Displays success message with assigned task ID or error message if validation fails.
        """
        print("\n--- Add New Task ---")

        title = input("Enter task title: ")
        description = input("Enter task description (optional): ")

        try:
            task = self._task_service.add_task(title, description)
            print(f"[OK] Task added successfully! (ID: {task.id})")
        except ValueError as e:
            print(f"[ERROR] Error: {str(e)}")

    def mark_complete_interactive(self) -> None:
        """
        Prompt user for task ID and mark it as complete.

        Displays success message or error if task not found or input is invalid.
        """
        print("\n--- Mark Task as Complete ---")

        try:
            task_id_str = input("Enter task ID: ")
            task_id = int(task_id_str)

            task = self._task_service.mark_task_complete(task_id)

            if task is None:
                print(f"[ERROR] Error: Task with ID {task_id} not found.")
            else:
                print("[OK] Task marked as complete!")

        except ValueError as e:
            if "invalid literal" in str(e) or "not a number" in str(e):
                print("[ERROR] Error: Invalid ID. Please enter a number.")
            else:
                print(f"[ERROR] Error: {str(e)}")

    def mark_incomplete_interactive(self) -> None:
        """
        Prompt user for task ID and mark it as incomplete.

        Displays success message or error if task not found or input is invalid.
        """
        print("\n--- Mark Task as Incomplete ---")

        try:
            task_id_str = input("Enter task ID: ")
            task_id = int(task_id_str)

            task = self._task_service.mark_task_incomplete(task_id)

            if task is None:
                print(f"[ERROR] Error: Task with ID {task_id} not found.")
            else:
                print("[OK] Task marked as incomplete!")

        except ValueError as e:
            if "invalid literal" in str(e) or "not a number" in str(e):
                print("[ERROR] Error: Invalid ID. Please enter a number.")
            else:
                print(f"[ERROR] Error: {str(e)}")

    def update_task_interactive(self) -> None:
        """
        Prompt user for task ID and updated fields.

        Allows updating title and/or description.
        Empty input keeps current value.
        Displays success message or error if task not found or validation fails.
        """
        print("\n--- Update Task ---")

        try:
            task_id_str = input("Enter task ID: ")
            task_id = int(task_id_str)

            new_title = input("Enter new title (leave empty to keep current): ")
            new_description = input("Enter new description (leave empty to keep current): ")

            # Convert empty strings to None (keep current values)
            title = new_title if new_title.strip() else None
            description = new_description if new_description.strip() else None

            task = self._task_service.update_task(task_id, title, description)

            if task is None:
                print(f"[ERROR] Error: Task with ID {task_id} not found.")
            else:
                print("[OK] Task updated successfully!")

        except ValueError as e:
            if "invalid literal" in str(e) or "not a number" in str(e):
                print("[ERROR] Error: Invalid ID. Please enter a number.")
            else:
                print(f"[ERROR] Error: {str(e)}")

    def delete_task_interactive(self) -> None:
        """
        Prompt user for task ID and delete it.

        Displays success message or error if task not found or input is invalid.
        """
        print("\n--- Delete Task ---")

        try:
            task_id_str = input("Enter task ID: ")
            task_id = int(task_id_str)

            deleted = self._task_service.delete_task(task_id)

            if not deleted:
                print(f"[ERROR] Error: Task with ID {task_id} not found.")
            else:
                print("[OK] Task deleted successfully!")

        except ValueError as e:
            if "invalid literal" in str(e) or "not a number" in str(e):
                print("[ERROR] Error: Invalid ID. Please enter a number.")
            else:
                print(f"[ERROR] Error: {str(e)}")

    def display_menu(self) -> None:
        """
        Display the main menu with all available options.
        """
        print("\nWelcome to Phase I Todo List Manager")
        print("====================================")
        print()
        print("Main Menu:")
        print("1. View all tasks")
        print("2. Add a new task")
        print("3. Update a task")
        print("4. Delete a task")
        print("5. Mark task as complete")
        print("6. Mark task as incomplete")
        print("7. Exit")
        print()

    def get_menu_choice(self) -> int:
        """
        Get and validate user's menu choice.

        Returns:
            Valid menu choice (1-7), or 0 to signal re-prompt on error
        """
        try:
            choice = int(input("Enter your choice (1-7): "))

            if choice < 1 or choice > 7:
                print("[ERROR] Error: Invalid choice. Please enter a number between 1 and 7.")
                return 0

            return choice

        except ValueError:
            print("[ERROR] Error: Invalid choice. Please enter a number between 1 and 7.")
            return 0

    def run(self) -> None:
        """
        Main application loop.

        Displays menu, processes user input, and dispatches to appropriate operations.
        Continues until user selects Exit option.
        """
        while True:
            self.display_menu()
            choice = self.get_menu_choice()

            # Re-prompt on invalid input
            if choice == 0:
                continue

            # Execute selected operation
            if choice == 1:
                self.view_all_tasks()
            elif choice == 2:
                self.add_task_interactive()
            elif choice == 3:
                self.update_task_interactive()
            elif choice == 4:
                self.delete_task_interactive()
            elif choice == 5:
                self.mark_complete_interactive()
            elif choice == 6:
                self.mark_incomplete_interactive()
            elif choice == 7:
                print("\nGoodbye!")
                break

            # Spacing between operations
            print()
