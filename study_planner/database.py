import sqlite3
from study_planner.models import (
    Course,
    CourseNotFoundError,
    Task,
    TaskNotFoundError
    )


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
        
        
    def add_course(self, name: str, teacher: str | None = None,
                   credits: int | None = None) -> Course:
        """Add a course to the database and return it."""
        with self._connection:
            cursor = self._connection.execute(
                "INSERT INTO courses (name, teacher, credits) VALUES (?, ?, ?)",
                (name, teacher, credits)
                )
        return Course(cursor.lastrowid, name, teacher, credits)
    
    def get_courses(self) -> list[Course]:
        """Return all courses ordered by ID."""
        rows = self._connection.execute(
            "SELECT id, name, teacher, credits FROM courses ORDER BY id"
            ).fetchall()
        return [Course(*row) for row in rows]
    
    def get_course(self, course_id: int) -> Course:
        """Return the course with this ID or raise CourseNotFoundError."""
        row = self._connection.execute(
            "SELECT id, name, teacher, credits FROM courses WHERE id = ?",
            (course_id,)
        ).fetchone()

        if row is None:
            raise CourseNotFoundError(f"There is no course with ID {course_id}.")

        return Course(*row)
    
    def update_course(self, course_id: int, name: str,
                      teacher: str | None = None,
                      credits: int | None = None) -> Course:
        """Update an existing course and return it."""
        self.get_course(course_id)

        with self._connection:
            self._connection.execute(
                "UPDATE courses SET name = ?, teacher = ?, credits = ? WHERE id = ?",
                (name, teacher, credits, course_id)
            )

        return self.get_course(course_id)
    
    def delete_course(self, course_id: int) -> None:
        """Delete a course by ID if it has no linked tasks."""
        self.get_course(course_id)

        with self._connection:
            self._connection.execute(
                "DELETE FROM courses WHERE id = ?",
                (course_id,)
            )
            
    def add_task(self, course_id: int, title: str, deadline: str,
                 description: str | None = None,
                 planned_date: str | None = None) -> Task:
        """Add a task to an existing course and return it."""
        self.get_course(course_id)

        with self._connection:
            cursor = self._connection.execute(
                """INSERT INTO tasks
                   (course_id, title, deadline, description, planned_date)
                   VALUES (?, ?, ?, ?, ?)""",
                (course_id, title, deadline, description, planned_date)
            )

        return Task(cursor.lastrowid, course_id, title, deadline,
                    description, planned_date)
    
    def get_tasks(self) -> list[Task]:
        """Return all tasks ordered by ID."""
        rows = self._connection.execute(
            """SELECT id, course_id, title, deadline, description,
                      planned_date, completed
               FROM tasks
               ORDER BY id""" 
        ).fetchall()

        return [self._row_to_task(row) for row in rows]

    def _row_to_task(self, row: tuple) -> Task:
        """Convert a database row into a Task object."""
        return Task(*row[:6], bool(row[6]))
    
    def get_task(self, task_id: int) -> Task:
        """Return the task with this ID or raise TaskNotFoundError."""
        row = self._connection.execute(
            """SELECT id, course_id, title, deadline, description,
                      planned_date, completed
               FROM tasks
               WHERE id = ?""",
            (task_id,)
        ).fetchone()

        if row is None:
            raise TaskNotFoundError(f"There is no task with ID {task_id}.")

        return self._row_to_task(row)
    
    def update_task(self, task_id: int, course_id: int, title: str,
                    deadline: str, description: str | None = None,
                    planned_date: str | None = None) -> Task:
        """Update an existing task and return it."""
        self.get_task(task_id)
        self.get_course(course_id)

        with self._connection:
            self._connection.execute(
                """UPDATE tasks
                   SET course_id = ?, title = ?, deadline = ?,
                       description = ?, planned_date = ?
                   WHERE id = ?""",
                (course_id, title, deadline, description, planned_date, task_id)
            )

        return self.get_task(task_id)
    
    def delete_task(self, task_id: int) -> None:
        """Delete a task by ID."""
        self.get_task(task_id)
    
        with self._connection:
            self._connection.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,)
            )
            
    def set_task_completed(self, task_id: int, completed: bool) -> Task:
        """Mark a task as completed or incomplete."""
        self.get_task(task_id)

        with self._connection:
            self._connection.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (int(completed), task_id)
            )

        return self.get_task(task_id)