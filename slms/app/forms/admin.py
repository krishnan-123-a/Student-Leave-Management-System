from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField, \
    DateField, FileField, IntegerField, DecimalField, SelectMultipleField, widgets
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional, NumberRange
from flask_wtf.file import FileField, FileAllowed, FileRequired
from app.models import User, Role, Department, Course, Faculty
from app import db

class CreateUserForm(FlaskForm):
    """Form for creating a new user (admin only)"""
    username = StringField('Username', 
                         validators=[DataRequired(), Length(min=4, max=20)],
                         render_kw={"placeholder": "Choose a username"})
    
    email = StringField('Email',
                       validators=[DataRequired(), Email()],
                       render_kw={"placeholder": "Email address"})
    
    first_name = StringField('First Name', 
                           validators=[DataRequired(), Length(max=50)],
                           render_kw={"placeholder": "First name"})
    
    last_name = StringField('Last Name', 
                          validators=[DataRequired(), Length(max=50)],
                          render_kw={"placeholder": "Last name"})
    
    phone_number = StringField('Phone Number',
                             validators=[Length(max=20)],
                             render_kw={"placeholder": "Phone number (optional)"})
    
    password = PasswordField('Password', 
                           validators=[DataRequired(), 
                                      Length(min=8, message='Password must be at least 8 characters long')],
                           render_kw={"placeholder": "Create a password"})
    
    confirm_password = PasswordField('Confirm Password',
                                   validators=[DataRequired(), 
                                              EqualTo('password', message='Passwords must match')],
                                   render_kw={"placeholder": "Confirm password"})
    
    roles = SelectMultipleField('Roles',
                              coerce=int,
                              validators=[DataRequired()],
                              widget=widgets.ListWidget(prefix_label=False),
                              option_widget=widgets.CheckboxInput())
    
    is_active = BooleanField('Active', default=True)
    
    submit = SubmitField('Create User')
    
    def __init__(self, *args, **kwargs):
        super(CreateUserForm, self).__init__(*args, **kwargs)
        # Populate roles dynamically
        self.roles.choices = [(role.id, role.name.capitalize()) 
                             for role in Role.query.order_by('name').all()]
    
    def validate_username(self, username):
        """Check if username is already taken"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is already taken. Please choose a different one.')
    
    def validate_email(self, email):
        """Check if email is already registered"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already registered. Please use a different one.')


class EditUserForm(FlaskForm):
    """Form for editing an existing user (admin only)"""
    username = StringField('Username', 
                         validators=[DataRequired(), Length(min=4, max=20)],
                         render_kw={"placeholder": "Username"})
    
    email = StringField('Email',
                       validators=[DataRequired(), Email()],
                       render_kw={"placeholder": "Email address"})
    
    first_name = StringField('First Name', 
                           validators=[DataRequired(), Length(max=50)],
                           render_kw={"placeholder": "First name"})
    
    last_name = StringField('Last Name', 
                          validators=[DataRequired(), Length(max=50)],
                          render_kw={"placeholder": "Last name"})
    
    phone_number = StringField('Phone Number',
                             validators=[Length(max=20)],
                             render_kw={"placeholder": "Phone number"})
    
    password = PasswordField('New Password',
                           validators=[Optional(),
                                      Length(min=8, message='Password must be at least 8 characters long')],
                           render_kw={"placeholder": "Leave blank to keep current password"})
    
    confirm_password = PasswordField('Confirm New Password',
                                   validators=[EqualTo('password', message='Passwords must match')],
                                   render_kw={"placeholder": "Confirm new password"})
    
    roles = SelectMultipleField('Roles',
                              coerce=int,
                              validators=[DataRequired()],
                              widget=widgets.ListWidget(prefix_label=False),
                              option_widget=widgets.CheckboxInput())
    
    is_active = BooleanField('Active', default=True)
    
    submit = SubmitField('Update User')
    
    def __init__(self, original_username, original_email, *args, **kwargs):
        super(EditUserForm, self).__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email
        # Populate roles dynamically
        self.roles.choices = [(role.id, role.name.capitalize()) 
                             for role in Role.query.order_by('name').all()]
    
    def validate_username(self, username):
        """Check if username is already taken (excluding current user)"""
        if username.data != self.original_username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('That username is already taken. Please choose a different one.')
    
    def validate_email(self, email):
        """Check if email is already registered (excluding current user)"""
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('That email is already registered. Please use a different one.')


class CreateDepartmentForm(FlaskForm):
    """Form for creating a new department"""
    name = StringField('Department Name',
                      validators=[DataRequired(), Length(max=100)],
                      render_kw={"placeholder": "Enter department name"})
    
    code = StringField('Department Code',
                      validators=[DataRequired(), Length(max=10)],
                      render_kw={"placeholder": "Enter department code (e.g., CS, MATH)"})
    
    description = TextAreaField('Description',
                              validators=[Optional(), Length(max=500)],
                              render_kw={"placeholder": "Enter department description (optional)",
                                        "rows": 4})
    
    submit = SubmitField('Create Department')
    
    def validate_code(self, code):
        """Check if department code already exists"""
        department = Department.query.filter_by(code=code.data.upper()).first()
        if department:
            raise ValidationError('A department with this code already exists.')


class CreateCourseForm(FlaskForm):
    """Form for creating a new course"""
    code = StringField('Course Code',
                      validators=[DataRequired(), Length(max=20)],
                      render_kw={"placeholder": "e.g., CS101"})
    
    name = StringField('Course Name',
                      validators=[DataRequired(), Length(max=200)],
                      render_kw={"placeholder": "Enter course name"})
    
    description = TextAreaField('Description',
                              validators=[Optional(), Length(max=1000)],
                              render_kw={"placeholder": "Enter course description (optional)",
                                        "rows": 4})
    
    credits = IntegerField('Credits',
                         validators=[DataRequired(), NumberRange(min=1, max=10)],
                         default=3,
                         render_kw={"placeholder": "Number of credits"})
    
    department_id = SelectField('Department',
                              coerce=int,
                              validators=[DataRequired()],
                              render_kw={"class": "form-control"})
    
    is_active = BooleanField('Active', default=True)
    
    submit = SubmitField('Create Course')
    
    def __init__(self, *args, **kwargs):
        super(CreateCourseForm, self).__init__(*args, **kwargs)
        # Populate departments dynamically
        self.department_id.choices = [(d.id, f"{d.code} - {d.name}") 
                                    for d in Department.query.order_by('code').all()]
    
    def validate_code(self, code):
        """Check if course code already exists in the department"""
        course = Course.query.filter_by(
            code=code.data.upper(),
            department_id=self.department_id.data
        ).first()
        
        if course:
            raise ValidationError('A course with this code already exists in the selected department.')


class BulkUploadForm(FlaskForm):
    """Form for bulk uploading users via CSV"""
    file = FileField('CSV File',
                    validators=[
                        FileRequired(),
                        FileAllowed(['csv'], 'CSV files only!')
                    ],
                    render_kw={"accept": ".csv"})
    
    send_welcome_email = BooleanField('Send welcome email with login details', default=True)
    
    submit = SubmitField('Upload and Process')


class AssignFacultyForm(FlaskForm):
    """Form for assigning faculty to courses"""
    faculty_id = SelectField('Faculty', 
                           coerce=int,
                           validators=[DataRequired()],
                           render_kw={"class": "form-select"})
    course_id = SelectField('Course',
                          coerce=int,
                          validators=[DataRequired()],
                          render_kw={"class": "form-select"})
    is_primary = BooleanField('Primary Instructor', default=False)
    submit = SubmitField('Assign Faculty')
    
    def __init__(self, *args, **kwargs):
        super(AssignFacultyForm, self).__init__(*args, **kwargs)
        # Populate faculty and course dropdowns
        self.faculty_id.choices = [
            (f.user_id, f"{f.user.get_full_name()} ({f.department.code if f.department else 'No Dept'})") 
            for f in Faculty.query.join(User).order_by(User.last_name, User.first_name).all()
        ]
        self.course_id.choices = [
            (c.id, f"{c.code} - {c.name}") 
            for c in Course.query.order_by(Course.code).all()
        ]


class SystemSettingsForm(FlaskForm):
    """Form for system settings"""
    site_name = StringField('Site Name',
                          validators=[DataRequired(), Length(max=100)],
                          render_kw={"placeholder": "Enter site name"})
    
    site_url = StringField('Site URL',
                          validators=[DataRequired(), Length(max=200)],
                          render_kw={"placeholder": "https://example.com"})
    
    admin_email = StringField('Admin Email',
                            validators=[DataRequired(), Email()],
                            render_kw={"placeholder": "admin@example.com"})
    
    items_per_page = IntegerField('Items Per Page',
                                 validators=[DataRequired(), NumberRange(min=5, max=100)],
                                 default=10)
    
    mail_server = StringField('Mail Server',
                            validators=[DataRequired(), Length(max=200)],
                            render_kw={"placeholder": "smtp.example.com"})
    
    mail_port = IntegerField('Mail Port',
                           validators=[DataRequired(), NumberRange(min=1, max=65535)],
                           default=587)
    
    mail_use_tls = BooleanField('Use TLS', default=True)
    mail_use_ssl = BooleanField('Use SSL', default=False)
    
    mail_username = StringField('Mail Username',
                              validators=[DataRequired(), Length(max=200)],
                              render_kw={"placeholder": "username@example.com"})
    
    mail_password = PasswordField('Mail Password',
                                validators=[Optional()],
                                render_kw={"placeholder": "Leave blank to keep current password"})
    
    submit = SubmitField('Save Settings')


class BackupForm(FlaskForm):
    """Form for database backup"""
    backup_type = SelectField('Backup Type',
                            choices=[
                                ('full', 'Full Backup (Database + Uploads)'),
                                ('db_only', 'Database Only'),
                                ('uploads_only', 'Uploads Only')
                            ],
                            default='full')
    
    submit = SubmitField('Create Backup')


class RestoreForm(FlaskForm):
    """Form for restoring from backup"""
    backup_file = FileField('Backup File',
                          validators=[
                              FileRequired(),
                              FileAllowed(['sql', 'sqlite', 'db', 'zip', 'tar', 'gz'], 
                                        'Backup files only!')
                          ])
    
    submit = SubmitField('Restore from Backup')
    
    def validate_backup_file(self, field):
        """Validate the backup file"""
        # Add custom validation if needed
        pass
