import os

from study_planner.database import StudyPlannerDatabase


def clear_screen() -> None:
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def run(db: StudyPlannerDatabase) -> None:
    """Display the main menu and handle user choices."""
    while True:
        clear_screen()

        print()
        print("=" * 47)
        print("STUDY PLANNER".center(47))
        print("=" * 47)
        print()
        print("    1. Manage courses")
        print("    2. Manage tasks")
        print("    3. Planning & deadlines")
        print("    4. Export CSV report")
        print()
        print("    0. Exit")
        print()
        print("=" * 47)

        choice = input("Choose an option: ").strip()

        if choice == "0":
            print("Goodbye!")
            break
        elif choice in ("1", "2", "3", "4"):
            input("This feature is not available yet. Press Enter to continue...")
        else:
            input("Invalid option. Press Enter to try again...")