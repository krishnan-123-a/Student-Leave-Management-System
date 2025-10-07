from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from flask_wtf.file import FileField, FileAllowed
from app.models.user import User
from app import db

class RegistrationForm(FlaskForm):
    """Form for user registration"""
    username = StringField('Username', 
                         validators=[DataRequired(), Length(min=4, max=20)],
                         render_kw={"placeholder": "Choose a username"})
    
    email = StringField('Email',
                       validators=[DataRequired(), Email()],
                       render_kw={"placeholder": "Your email address"})
    
    password = PasswordField('Password', 
                           validators=[DataRequired(), 
                                      Length(min=8, message='Password must be at least 8 characters long')],
                           render_kw={"placeholder": "Create a password"})
    
    confirm_password = PasswordField('Confirm Password',
                                   validators=[DataRequired(), 
                                              EqualTo('password', message='Passwords must match')],
                                   render_kw={"placeholder": "Confirm your password"})
    
    first_name = StringField('First Name', 
                           validators=[DataRequired(), Length(max=50)],
                           render_kw={"placeholder": "First name"})
    
    last_name = StringField('Last Name', 
                          validators=[DataRequired(), Length(max=50)],
                          render_kw={"placeholder": "Last name"})
    
    phone_number = StringField('Phone Number',
                             validators=[Length(max=20)],
                             render_kw={"placeholder": "Phone number (optional)"})
    
    submit = SubmitField('Sign Up')
    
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


class LoginForm(FlaskForm):
    """Form for user login"""
    email = StringField('Email',
                       validators=[DataRequired(), Email()],
                       render_kw={"placeholder": "Enter your email"})
    
    password = PasswordField('Password',
                           validators=[DataRequired()],
                           render_kw={"placeholder": "Enter your password"})
    
    remember = BooleanField('Remember Me')
    submit = SubmitField('Log In')


class ForgotPasswordForm(FlaskForm):
    """Form for requesting a password reset"""
    email = StringField('Email',
                       validators=[DataRequired(), Email()],
                       render_kw={"placeholder": "Enter your email address"})
    
    submit = SubmitField('Request Password Reset')
    
    def validate_email(self, email):
        """Check if email exists in the database"""
        user = User.query.filter_by(email=email.data).first()
        if user is None:
            raise ValidationError('There is no account with that email. Please register first.')


class ResetPasswordForm(FlaskForm):
    """Form for resetting a password"""
    password = PasswordField('New Password', 
                           validators=[DataRequired(), 
                                      Length(min=8, message='Password must be at least 8 characters long')],
                           render_kw={"placeholder": "Enter a new password"})
    
    confirm_password = PasswordField('Confirm New Password',
                                   validators=[DataRequired(), 
                                              EqualTo('password', message='Passwords must match')],
                                   render_kw={"placeholder": "Confirm your new password"})
    
    submit = SubmitField('Reset Password')


class ChangePasswordForm(FlaskForm):
    """Form for changing password"""
    current_password = PasswordField('Current Password',
                                   validators=[DataRequired()],
                                   render_kw={"placeholder": "Enter your current password"})
    
    new_password = PasswordField('New Password',
                               validators=[DataRequired(),
                                          Length(min=8, message='Password must be at least 8 characters long')],
                               render_kw={"placeholder": "Enter your new password"})
    
    confirm_password = PasswordField('Confirm New Password',
                                   validators=[DataRequired(),
                                              EqualTo('new_password', message='Passwords must match')],
                                   render_kw={"placeholder": "Confirm your new password"})
    
    submit = SubmitField('Change Password')


class UpdateProfileForm(FlaskForm):
    """Form for updating user profile"""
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
    
    profile_picture = FileField('Profile Picture',
                              validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    
    submit = SubmitField('Update Profile')
    
    def __init__(self, original_username, original_email, *args, **kwargs):
        super(UpdateProfileForm, self).__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email
    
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
