import json
import sqlite3
import sys
from pathlib import Path

from study_planner.cli import run
from study_planner.database import StudyPlannerDatabase


HERE = Path(__file__).parent
SETTINGS = HERE / "settings.json"


def load_settings() -> dict:
    """Load the settings from the JSON file."""
    try:
        with SETTINGS.open("r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        sys.exit("Settings file not found. Copy settings.example.json to settings.json.")


def main() -> None:
    """Start the study planner and manage the database connection."""
    settings = load_settings()
    connection = sqlite3.connect(HERE / settings["database"])

    try:
        db = StudyPlannerDatabase(connection)
        run(db)
    finally:
        connection.close()


if __name__ == "__main__":
    main()