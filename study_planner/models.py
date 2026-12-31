from dataclasses import dataclass


class CourseNotFoundError(Exception):
    """Raised when a course ID is not in the database."""
    
class TaskNotFoundError(Exception):
    """Raised when a task ID is not in the database."""
    
    
@dataclass 
class Course:
    """Represent a course in the study planner."""
    
    id: int
    name: str 
    teacher: str | None = None
    credits: int | None = None
    
    
@dataclass
class Task:
    """Represent a study task linked to a course."""
    
    id: int
    course_id: int 
    title: str
    deadline: str
    description: str | None = None
    planned_date: str | None = None
    completed: bool = False
    