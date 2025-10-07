"""Initialize models package."""
from app import db

# Import all models to register them with SQLAlchemy
from .base import BaseModel
from .user import User, Role, UserRole
from .department import Department, Course, Student, Faculty
from .leave import Leave, LeaveStatus, LeaveType, LeaveBalance
from .leave_comment import LeaveComment
from .notification import Notification

# This allows for easier imports in other files
__all__ = [
    'User', 'Role', 'UserRole',
    'Leave', 'LeaveStatus', 'LeaveType', 'LeaveBalance', 'LeaveComment',
    'Notification',
    'Department', 'Course',
    'Student', 'Faculty',
    'db'
]
