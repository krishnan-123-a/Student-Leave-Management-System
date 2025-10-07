# This file makes the forms directory a Python package
# Import all forms here to make them available when importing from app.forms
from .auth import RegistrationForm, LoginForm, ForgotPasswordForm, ResetPasswordForm
from .admin import CreateUserForm, EditUserForm, CreateDepartmentForm, CreateCourseForm, BulkUploadForm
from .student import LeaveApplicationForm, EditProfileForm
from .faculty import ProcessLeaveForm, LeaveFilterForm, SendMessageForm

# This allows for easier imports in other files
__all__ = [
    'RegistrationForm', 'LoginForm', 'ForgotPasswordForm', 'ResetPasswordForm',
    'CreateUserForm', 'EditUserForm', 'CreateDepartmentForm', 'CreateCourseForm', 'BulkUploadForm',
    'LeaveApplicationForm', 'EditProfileForm',
    'ProcessLeaveForm', 'LeaveFilterForm', 'SendMessageForm'
]
