# This file makes the routes directory a Python package
# Import all route blueprints here to make them available when importing from app.routes
from .auth import auth as auth_blueprint
from .main import main as main_blueprint
from .admin import admin as admin_blueprint
from .student import student as student_blueprint
from .faculty import faculty as faculty_blueprint

# This allows for easier imports in other files
__all__ = [
    'auth_blueprint',
    'main_blueprint',
    'admin_blueprint',
    'student_blueprint',
    'faculty_blueprint'
]
