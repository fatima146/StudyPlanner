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