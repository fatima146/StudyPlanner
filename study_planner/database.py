import sqlite3


SCHEMA = """
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (trim(name) <> ''),
    teacher TEXT,
    credits INTEGER CHECK (credits > 0)
    );

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    course_id INTEGER NOT NULL REFERENCES courses(id),
    title TEXT NOT NULL CHECK (trim(title) <> ''),
    deadline TEXT NOT NULL,
    description TEXT,
    planned_date TEXT,
    completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN(0,1))    
    );
"""


class StudyPlannerDatabase:
    """Manage database operations for the study planner."""
    
    def __init__(self, connection: sqlite3.Connection):
        """Initialize the database connection and create the tables."""
        self._connection = connection
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.executescript(SCHEMA)
        