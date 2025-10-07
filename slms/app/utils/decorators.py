from functools import wraps
from flask import abort, current_app, flash, redirect, url_for, request
from flask_login import current_user
from app.models import Role

def admin_required(f):
    """Require admin role to access the route"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.has_role('admin'):
            if current_app.config.get('LOGIN_DISABLED'):
                return f(*args, **kwargs)
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def faculty_required(f):
    """Require faculty role to access the route"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.has_role('faculty'):
            if current_app.config.get('LOGIN_DISABLED'):
                return f(*args, **kwargs)
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    """Require student role to access the route"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.has_role('student'):
            if current_app.config.get('LOGIN_DISABLED'):
                return f(*args, **kwargs)
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*role_names):
    """Require any of the specified roles to access the route"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or not any(current_user.has_role(role) for role in role_names):
                if current_app.config.get('LOGIN_DISABLED'):
                    return f(*args, **kwargs)
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('main.index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def anonymous_required(f):
    """Require that the user is not logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_authenticated:
            flash('You are already logged in.', 'info')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def confirm_required(message=None, redirect_url=None):
    """Require user to confirm an action"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if request.method == 'GET':
                return redirect(redirect_url or url_for('main.index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator
