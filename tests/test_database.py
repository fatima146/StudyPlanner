import sqlite3

import pytest

from study_planner.database import StudyPlannerDatabase
from study_planner.models import CourseNotFoundError, TaskNotFoundError


@pytest.fixture
def db():
    """Provide a fresh in-memory database for each test."""
    connection = sqlite3.connect(":memory:")
    database = StudyPlannerDatabase(connection)
    yield database
    connection.close()
    
    
def test_add_course(db):
    """Check that an added course can be retrieved from the database."""
    course = db.add_course("Programming in Python", "Elias Cappon", 5)

    result = db.get_course(course.id)

    assert result.name == "Programming in Python"
    assert result.teacher == "Elias Cappon"
    assert result.credits == 5    
    
    
def test_get_missing_course(db):
    """Check that retrieving a missing course raises CourseNotFoundError."""
    with pytest.raises(CourseNotFoundError):
        db.get_course(99)
      
        
def test_add_task(db):
    """Check that an added task is linked to the correct course."""
    course = db.add_course("Programming in Python")

    task = db.add_task(course.id, "Finish Python project", "2027-01-03")

    result = db.get_task(task.id)

    assert result.course_id == course.id
    assert result.title == "Finish Python project"
    assert result.deadline == "2027-01-03"
    assert result.completed is False


def test_duplicate_course_name(db):
    """Check that duplicate course names are rejected."""
    db.add_course("Data Analysis")

    with pytest.raises(sqlite3.IntegrityError):
        db.add_course("Data Analysis")


def test_get_missing_task(db):
    """Check that retrieving a missing task raises TaskNotFoundError."""
    with pytest.raises(TaskNotFoundError):
        db.get_task(99)
    

def test_delete_course_with_tasks(db):
    """Check that a course with linked tasks cannot be deleted."""
    course = db.add_course("Programming in Python")
    task = db.add_task(course.id, "Finish Python project", "2027-01-03")

    with pytest.raises(sqlite3.IntegrityError):
        db.delete_course(course.id)

    assert db.get_course(course.id) == course
    assert db.get_task(task.id) == task


def test_set_task_completed(db):
    """Check that a task can be completed and reopened."""
    course = db.add_course("Programming in Python")
    task = db.add_task(course.id, "Finish Python project", "2027-01-03")

    db.set_task_completed(task.id, True)
    assert db.get_task(task.id).completed is True

    db.set_task_completed(task.id, False)
    assert db.get_task(task.id).completed is False
    
    
def test_update_task_course(db):
    """Check that a task can be reassigned to another course."""
    course1 = db.add_course("Programming in Python")
    course2 = db.add_course("Data Analysis")

    task = db.add_task(course1.id, "Prepare dataset", "2027-01-05")

    db.update_task(task.id, course2.id, task.title, task.deadline)

    result = db.get_task(task.id)

    assert result.course_id == course2.id
    assert result.title == task.title
    assert result.deadline == task.deadline